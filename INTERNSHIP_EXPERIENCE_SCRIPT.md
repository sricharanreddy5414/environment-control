# Internship experience script

About one and a half minutes. Speak only the lines below. Do not add a mentor quote, a meeting, a company placement, or a result that is not in this repository.

## 0:00 – 0:25

> My Unified Mentor project is a multi-environment infrastructure design. The problem I worked on was how development, staging, and production can stay separate before anyone creates an AWS account. I kept the work local. I did not run terraform apply, I did not create accounts, and I did not turn on NAT, EC2, RDS, or Cost Explorer.

## 0:25 – 1:05

> What I practised was splitting Terraform into modules and three roots, putting a lock file on the state design, and writing OPA rules that reject a public bucket or an open SSH rule before apply. Production is a manual GitHub workflow with a confirmation phrase. I also built a Streamlit dashboard so a reviewer can see the operating picture. Every cost, health, and deployment row on that dashboard is simulated, and the account IDs are placeholders.

> The public repository is github.com/sricharanreddy5414/environment-control. The public dashboard is the environment-control app on Streamlit Community Cloud. Publishing those did not create AWS resources.

## 1:05 – 1:30

> The useful limit I hit was the difference between a local test and a hosted one. Locally the suite passed. On GitHub, the Terraform and OPA jobs passed, and the Python job failed because OPA was not installed on that job. I recorded that failure instead of calling the workflow green. The experience video and the portal submission are still to do. I will submit the portal myself after I record both videos.
