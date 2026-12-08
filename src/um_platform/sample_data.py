"""Simulated operating data for the dashboard.

Every value in this module is a demonstration figure. It is not a reading from
AWS, Cost Explorer, or a GitHub Actions run.
"""

from __future__ import annotations

from um_platform.cost import AS_OF, BUDGETS, simulated_history, simulated_month_to_date
from um_platform.status import APPROVAL_GATES

ENVIRONMENTS = {
    "dev": {
        "key": "dev",
        "title": "Development",
        "account_id": "222222222222",
        "region": "ap-south-1",
        "vpc_cidr": "10.10.0.0/16",
        "state_key": "env/dev/terraform.tfstate",
        "state_bucket": "um-iac-tfstate-dev-example",
        "encryption": "AES256",
        "log_retention_days": 7,
        "budget_usd": BUDGETS["dev"],
        "nat_enabled": False,
        "flow_logs": False,
        "force_destroy": False,
        "data_classification": "internal",
        "cost_center": "CC-UM-DEV",
        "github_environment": "development",
        "health": "healthy",
        "health_detail": "Simulated design checks pass. No AWS resources exist.",
    },
    "staging": {
        "key": "staging",
        "title": "Staging",
        "account_id": "333333333333",
        "region": "ap-south-1",
        "vpc_cidr": "10.20.0.0/16",
        "state_key": "env/staging/terraform.tfstate",
        "state_bucket": "um-iac-tfstate-staging-example",
        "encryption": "AES256",
        "log_retention_days": 14,
        "budget_usd": BUDGETS["staging"],
        "nat_enabled": False,
        "flow_logs": False,
        "force_destroy": False,
        "data_classification": "internal",
        "cost_center": "CC-UM-STG",
        "github_environment": "staging",
        "health": "healthy",
        "health_detail": "Simulated promotion candidate. Apply has not been run.",
    },
    "prod": {
        "key": "prod",
        "title": "Production",
        "account_id": "444444444444",
        "region": "ap-south-1",
        "vpc_cidr": "10.30.0.0/16",
        "state_key": "env/prod/terraform.tfstate",
        "state_bucket": "um-iac-tfstate-prod-example",
        "encryption": "aws:kms",
        "log_retention_days": 30,
        "budget_usd": BUDGETS["prod"],
        "nat_enabled": False,
        "flow_logs": False,
        "force_destroy": False,
        "data_classification": "confidential",
        "cost_center": "CC-UM-PRD",
        "github_environment": "production",
        "health": "attention",
        "health_detail": "A simulated release is waiting for manual production approval.",
    },
}

DESIGNED_RESOURCES = [
    "VPC with DNS hostnames",
    "Internet gateway",
    "Two public subnets without automatic public IPs",
    "Two private subnets with no internet route",
    "S3 gateway endpoint",
    "Closed default security group",
    "Platform security group with HTTPS egress only",
    "Versioned, encrypted artifact bucket with public access blocked",
    "GitHub OIDC provider and scoped Terraform role",
    "CloudWatch log group and encrypted SNS topic",
    "Monthly cost budget filtered on the Environment tag",
]


def designed_resources(environment: str) -> list[str]:
    resources = list(DESIGNED_RESOURCES)
    if environment == "prod":
        resources.append("Customer managed KMS key with rotation")
    return resources


DEPLOYMENTS = [
    {
        "when": "2026-12-08 09:10 IST",
        "environment": "dev",
        "action": "plan",
        "result": "succeeded",
        "note": "Simulated local plan. confirm_apply was not sent to AWS.",
    },
    {
        "when": "2026-12-07 16:40 IST",
        "environment": "staging",
        "action": "policy check",
        "result": "failed",
        "note": "Simulated OPA rejection of a public SSH rule. The rule was removed.",
    },
    {
        "when": "2026-12-07 17:05 IST",
        "environment": "staging",
        "action": "plan",
        "result": "succeeded",
        "note": "Simulated plan after the security group fix.",
    },
    {
        "when": "2026-12-01 11:00 IST",
        "environment": "prod",
        "action": "apply",
        "result": "blocked",
        "note": "Simulated gate. The confirmation phrase and reviewers were not provided.",
    },
    {
        "when": "2026-11-20 14:05 IST",
        "environment": "prod",
        "action": "apply",
        "result": "succeeded",
        "note": "Simulated historical apply used to illustrate the pipeline. It did not happen.",
    },
]

PIPELINE = [
    {"environment": "dev", "state": "ready", "detail": "Validation workflow can run without credentials."},
    {"environment": "staging", "state": "waiting", "detail": "Apply stays manual through the staging GitHub environment."},
    {"environment": "prod", "state": "blocked", "detail": "Requires the phrase deploy-production and production reviewers."},
]

POLICY_SCENARIOS = [
    {"policy": "s3_public", "scenario": "Bucket with all four public access blocks", "result": "pass"},
    {"policy": "s3_public", "scenario": "Bucket without a public access block", "result": "fail"},
    {"policy": "encryption", "scenario": "AES256 or aws:kms on every bucket", "result": "pass"},
    {"policy": "encryption", "scenario": "Unencrypted EBS volume", "result": "fail"},
    {"policy": "tags", "scenario": "Project, Environment, Owner, CostCenter, ManagedBy, DataClassification", "result": "pass"},
    {"policy": "security_groups", "scenario": "SSH from 0.0.0.0/0", "result": "fail"},
    {"policy": "security_groups", "scenario": "HTTPS ingress on 443", "result": "pass"},
    {"policy": "production", "scenario": "Production bucket with aws:kms and versioning", "result": "pass"},
    {"policy": "production", "scenario": "NAT gateway without NatApproval=approved", "result": "fail"},
    {"policy": "production", "scenario": "EC2 instance or RDS database", "result": "fail"},
]


def cost_snapshot() -> dict:
    return {
        "source": "simulated",
        "as_of": AS_OF.isoformat(),
        "month_to_date": simulated_month_to_date(),
        "history": simulated_history(),
        "budgets": dict(BUDGETS),
        "approval_gates": list(APPROVAL_GATES),
    }
