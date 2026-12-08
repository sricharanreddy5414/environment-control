.PHONY: fmt validate test-terraform opa pytest secret workflows verify dashboard

PATH := $(HOME)/.local/bin:$(PATH)
export PATH
PY := .venv/bin/python
PYTEST := .venv/bin/pytest

TF_DIRS := \
	terraform/modules/tagging \
	terraform/modules/networking \
	terraform/modules/s3 \
	terraform/modules/iam \
	terraform/modules/monitoring \
	terraform/modules/budgets \
	terraform/bootstrap \
	terraform/environments/dev \
	terraform/environments/staging \
	terraform/environments/prod \
	terraform/accounts/organization \
	terraform/accounts/cross-account

fmt:
	terraform fmt -recursive terraform

validate:
	@for dir in $(TF_DIRS); do \
		echo "== validate $$dir =="; \
		terraform -chdir=$$dir init -backend=false -input=false >/dev/null; \
		terraform -chdir=$$dir validate; \
	done

test-terraform:
	@for dir in $(TF_DIRS); do \
		echo "== terraform test $$dir =="; \
		terraform -chdir=$$dir init -backend=false -input=false >/dev/null; \
		terraform -chdir=$$dir test; \
	done

opa:
	opa test policies -v

pytest:
	$(PYTEST)

secret:
	PYTHONPATH=src $(PY) scripts/secret_scan.py

workflows:
	PYTHONPATH=src $(PY) scripts/review_workflows.py

verify: fmt validate test-terraform opa pytest secret workflows
	PYTHONPATH=src $(PY) scripts/record_verification.py

dashboard:
	$(PY) -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8741
