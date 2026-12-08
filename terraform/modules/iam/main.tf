resource "aws_iam_openid_connect_provider" "github" {
  count = var.create_oidc_provider && var.create_github_role ? 1 : 0

  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = var.github_oidc_thumbprints
  tags            = var.tags
}

resource "aws_iam_role" "github_terraform" {
  count = var.create_github_role ? 1 : 0

  name                 = "${var.name_prefix}-github-terraform"
  max_session_duration = 3600
  tags                 = var.tags

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid    = "GitHubActionsOidc"
      Effect = "Allow"
      Principal = {
        Federated = local.oidc_arn
      }
      Action = "sts:AssumeRoleWithWebIdentity"
      Condition = {
        StringEquals = {
          "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
        }
        StringLike = {
          "token.actions.githubusercontent.com:sub" = local.github_subject
        }
      }
    }]
  })

  lifecycle {
    precondition {
      condition     = var.create_oidc_provider || var.oidc_provider_arn != null
      error_message = "Set oidc_provider_arn when create_oidc_provider is false."
    }
  }
}

resource "aws_iam_role_policy" "github_terraform" {
  count = var.create_github_role ? 1 : 0

  name   = "terraform-execution"
  role   = aws_iam_role.github_terraform[0].id
  policy = jsonencode(local.execution_policy)
}

resource "aws_iam_role" "break_glass" {
  count = var.create_break_glass_role ? 1 : 0

  name                 = "${var.name_prefix}-break-glass"
  max_session_duration = 3600
  tags                 = var.tags

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid    = "TrustedRolesWithMfaAndExternalId"
      Effect = "Allow"
      Principal = {
        AWS = var.break_glass_principal_arns
      }
      Action = "sts:AssumeRole"
      Condition = {
        Bool = {
          "aws:MultiFactorAuthPresent" = "true"
        }
        StringEquals = {
          "sts:ExternalId" = var.break_glass_external_id
        }
      }
    }]
  })

  lifecycle {
    precondition {
      condition = !var.create_break_glass_role || (
        var.break_glass_external_id != null &&
        length(var.break_glass_external_id) >= 16 &&
        length(var.break_glass_principal_arns) > 0
      )
      error_message = "Break-glass role requires an external id of at least 16 characters and one IAM role principal."
    }
  }
}

resource "aws_iam_role_policy" "break_glass" {
  count = var.create_break_glass_role ? 1 : 0

  name   = "platform-read"
  role   = aws_iam_role.break_glass[0].id
  policy = jsonencode(local.break_glass_policy)
}
