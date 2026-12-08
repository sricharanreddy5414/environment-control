run "mandatory_tags_are_populated" {
  command = plan

  variables {
    environment = "dev"
    cost_center = "CC-UM-DEV"
  }

  assert {
    condition     = output.tags["Project"] == "unified-mentor-iac" && output.tags["Environment"] == "dev" && output.tags["CostCenter"] == "CC-UM-DEV" && output.tags["ManagedBy"] == "terraform" && output.tags["DataClassification"] == "internal"
    error_message = "Mandatory tags were not populated from defaults and inputs."
  }
}

run "rejects_unknown_environment" {
  command = plan

  variables {
    environment = "qa"
    cost_center = "CC-UM-DEV"
  }

  expect_failures = [var.environment]
}

run "rejects_override_of_mandatory_tag" {
  command = plan

  variables {
    environment = "dev"
    cost_center = "CC-UM-DEV"
    extra_tags = {
      Environment = "prod"
    }
  }

  expect_failures = [var.extra_tags]
}
