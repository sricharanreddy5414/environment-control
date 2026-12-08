locals {
  mandatory_tag_keys = [
    "Project",
    "Environment",
    "Owner",
    "CostCenter",
    "ManagedBy",
    "DataClassification",
  ]

  tags = merge(
    {
      Project            = var.project
      Environment        = var.environment
      Owner              = var.owner
      CostCenter         = var.cost_center
      ManagedBy          = var.managed_by
      DataClassification = var.data_classification
    },
    var.extra_tags,
  )
}
