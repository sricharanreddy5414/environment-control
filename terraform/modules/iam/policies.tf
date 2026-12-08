locals {
  github_subject = "repo:${var.github_org}/${var.github_repo}:environment:${var.github_environment}"
  oidc_arn = (
    var.create_oidc_provider
    ? try(aws_iam_openid_connect_provider.github[0].arn, null)
    : var.oidc_provider_arn
  )

  state_object_arn    = "arn:aws:s3:::${var.state_bucket_name}/${var.state_key_prefix}/*"
  state_bucket_arn    = "arn:aws:s3:::${var.state_bucket_name}"
  artifact_bucket_arn = "arn:aws:s3:::${var.artifact_bucket_name}"
  role_arn_pattern    = "arn:aws:iam::${var.account_id}:role/${var.name_prefix}-*"
  log_group_arn       = "arn:aws:logs:${var.aws_region}:${var.account_id}:log-group:/unified-mentor-iac/*"
  sns_arn_pattern     = "arn:aws:sns:${var.aws_region}:${var.account_id}:${var.name_prefix}-*"

  region_condition = {
    StringEquals = {
      "aws:RequestedRegion" = var.aws_region
    }
  }

  execution_policy = {
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "DenyUnapprovedPaidServicesAndLongLivedCredentials"
        Effect = "Deny"
        Action = [
          "ec2:RunInstances",
          "ec2:CreateNatGateway",
          "ec2:AllocateAddress",
          "rds:*",
          "eks:*",
          "elasticache:*",
          "redshift:*",
          "iam:CreateUser",
          "iam:CreateAccessKey",
          "iam:CreateLoginProfile",
          "iam:UpdateLoginProfile",
          "organizations:*",
        ]
        Resource = "*"
      },
      {
        Sid    = "TerraformStateList"
        Effect = "Allow"
        Action = [
          "s3:ListBucket",
          "s3:GetBucketLocation",
          "s3:GetBucketVersioning",
          "s3:GetEncryptionConfiguration",
          "s3:GetBucketPolicy",
          "s3:GetBucketPublicAccessBlock",
          "s3:GetLifecycleConfiguration",
          "s3:GetBucketTagging",
        ]
        Resource = local.state_bucket_arn
      },
      {
        Sid    = "TerraformStateObjects"
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
        ]
        Resource = local.state_object_arn
      },
      {
        Sid    = "ConfigureArtifactBucket"
        Effect = "Allow"
        Action = [
          "s3:CreateBucket",
          "s3:DeleteBucket",
          "s3:ListBucket",
          "s3:GetBucket*",
          "s3:PutBucket*",
          "s3:PutEncryptionConfiguration",
          "s3:PutLifecycleConfiguration",
          "s3:DeleteBucketPolicy",
        ]
        Resource = [
          local.artifact_bucket_arn,
          "${local.artifact_bucket_arn}/*",
        ]
      },
      {
        Sid    = "ManagePlatformRoles"
        Effect = "Allow"
        Action = [
          "iam:CreateRole",
          "iam:DeleteRole",
          "iam:GetRole",
          "iam:UpdateRole",
          "iam:UpdateAssumeRolePolicy",
          "iam:PutRolePolicy",
          "iam:GetRolePolicy",
          "iam:DeleteRolePolicy",
          "iam:ListRolePolicies",
          "iam:ListAttachedRolePolicies",
          "iam:ListInstanceProfilesForRole",
          "iam:TagRole",
          "iam:UntagRole",
        ]
        Resource = local.role_arn_pattern
      },
      {
        Sid    = "ManageGitHubOidcProvider"
        Effect = "Allow"
        Action = [
          "iam:CreateOpenIDConnectProvider",
          "iam:GetOpenIDConnectProvider",
          "iam:DeleteOpenIDConnectProvider",
          "iam:TagOpenIDConnectProvider",
          "iam:UpdateOpenIDConnectProviderThumbprint",
        ]
        Resource = "arn:aws:iam::${var.account_id}:oidc-provider/token.actions.githubusercontent.com"
      },
      {
        Sid      = "ListOidcProviders"
        Effect   = "Allow"
        Action   = ["iam:ListOpenIDConnectProviders"]
        Resource = "*"
      },
      {
        Sid    = "ManageNetworkInRegion"
        Effect = "Allow"
        Action = [
          "ec2:Describe*",
          "ec2:CreateVpc",
          "ec2:DeleteVpc",
          "ec2:ModifyVpcAttribute",
          "ec2:CreateSubnet",
          "ec2:DeleteSubnet",
          "ec2:ModifySubnetAttribute",
          "ec2:CreateRouteTable",
          "ec2:DeleteRouteTable",
          "ec2:AssociateRouteTable",
          "ec2:DisassociateRouteTable",
          "ec2:CreateRoute",
          "ec2:DeleteRoute",
          "ec2:ReplaceRoute",
          "ec2:CreateInternetGateway",
          "ec2:DeleteInternetGateway",
          "ec2:AttachInternetGateway",
          "ec2:DetachInternetGateway",
          "ec2:CreateSecurityGroup",
          "ec2:DeleteSecurityGroup",
          "ec2:AuthorizeSecurityGroupEgress",
          "ec2:RevokeSecurityGroupEgress",
          "ec2:AuthorizeSecurityGroupIngress",
          "ec2:RevokeSecurityGroupIngress",
          "ec2:CreateVpcEndpoint",
          "ec2:DeleteVpcEndpoints",
          "ec2:ModifyVpcEndpoint",
          "ec2:CreateFlowLogs",
          "ec2:DeleteFlowLogs",
          "ec2:CreateTags",
          "ec2:DeleteTags",
        ]
        Resource  = "*"
        Condition = local.region_condition
      },
      {
        Sid    = "ManagePlatformLogGroups"
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:DeleteLogGroup",
          "logs:DescribeLogGroups",
          "logs:PutRetentionPolicy",
          "logs:TagResource",
          "logs:UntagResource",
          "logs:ListTagsForResource",
          "logs:AssociateKmsKey",
          "logs:DisassociateKmsKey",
        ]
        Resource  = local.log_group_arn
        Condition = local.region_condition
      },
      {
        Sid    = "ManagePlatformTopics"
        Effect = "Allow"
        Action = [
          "sns:CreateTopic",
          "sns:DeleteTopic",
          "sns:SetTopicAttributes",
          "sns:GetTopicAttributes",
          "sns:TagResource",
          "sns:UntagResource",
          "sns:ListTagsForResource",
          "sns:Subscribe",
          "sns:Unsubscribe",
          "sns:GetSubscriptionAttributes",
          "sns:ListSubscriptionsByTopic",
        ]
        Resource  = local.sns_arn_pattern
        Condition = local.region_condition
      },
      {
        Sid    = "ManagePlatformBudgets"
        Effect = "Allow"
        Action = [
          "budgets:ModifyBudget",
          "budgets:ViewBudget",
        ]
        Resource = "arn:aws:budgets::${var.account_id}:budget/${var.name_prefix}-*"
      },
      {
        Sid    = "ManagePlatformKeys"
        Effect = "Allow"
        Action = [
          "kms:CreateKey",
          "kms:CreateAlias",
          "kms:DeleteAlias",
          "kms:DescribeKey",
          "kms:EnableKeyRotation",
          "kms:GetKeyPolicy",
          "kms:GetKeyRotationStatus",
          "kms:ListAliases",
          "kms:PutKeyPolicy",
          "kms:ScheduleKeyDeletion",
          "kms:TagResource",
          "kms:ListResourceTags",
        ]
        Resource  = "*"
        Condition = local.region_condition
      },
    ]
  }

  break_glass_policy = {
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "ReadPlatformConfiguration"
        Effect = "Allow"
        Action = [
          "ec2:Describe*",
          "s3:ListAllMyBuckets",
          "s3:ListBucket",
          "s3:GetBucketLocation",
          "s3:GetBucketVersioning",
          "s3:GetEncryptionConfiguration",
          "s3:GetBucketPolicy",
          "s3:GetBucketPublicAccessBlock",
          "s3:GetLifecycleConfiguration",
          "s3:GetBucketTagging",
          "iam:Get*",
          "iam:List*",
          "logs:Describe*",
          "logs:List*",
          "cloudwatch:Describe*",
          "cloudwatch:Get*",
          "cloudwatch:List*",
          "budgets:ViewBudget",
          "kms:Describe*",
          "kms:Get*",
          "kms:List*",
          "sts:GetCallerIdentity",
        ]
        Resource = "*"
      },
      {
        Sid    = "DenyDataAndSecretReads"
        Effect = "Deny"
        Action = [
          "s3:GetObject",
          "kms:Decrypt",
          "secretsmanager:GetSecretValue",
          "ssm:GetParameter",
          "ssm:GetParameters",
          "ssm:GetParameterHistory",
        ]
        Resource = "*"
      },
    ]
  }
}
