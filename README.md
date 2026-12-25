# CloudGuard — AWS Cloud Cost Governance

CloudGuard is a report-only AWS resource inventory and cost-governance starter project. It scans EC2 inventory, unattached EBS volumes and EC2 average CPU metrics, then displays review recommendations in a Flask dashboard.

## Safety and scope
- No AWS resource is deleted, stopped, resized or modified.
- A low CPU reading is only a screening signal, not proof of waste.
- Unattached EBS volumes may contain important data and remain billable.
- Stopped EC2 instances generally stop compute charges, but attached EBS storage can still incur charges.
- Cost Explorer is not used by this starter; AWS billing data may have separate permissions, delays or costs.

## Requirements
Python 3.10+, AWS CLI configured with credentials, and read-only permissions for EC2 describe APIs and CloudWatch GetMetricStatistics.

## Run locally
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set AWS_REGION and a strong FLASK_SECRET_KEY
python dashboard/app.py
```
Open `http://127.0.0.1:5001`. Keep the SSH tunnel open if using PuTTY local port forwarding.

## Run tests
```bash
source venv/bin/activate
pytest -q
```

## Run with Docker
```bash
cp .env.example .env
docker compose up --build -d
docker compose logs -f
```
The container needs AWS credentials. Prefer an EC2 instance profile or a securely mounted AWS credentials directory; never bake keys into the image or commit `.env`.

## Suggested IAM read-only permissions
Use a dedicated least-privilege policy with:
- `ec2:DescribeInstances`
- `ec2:DescribeVolumes`
- `cloudwatch:GetMetricStatistics`

Restrict the policy to the required region where practical. Do not attach AdministratorAccess for routine scanning.

## Project architecture
AWS EC2 + EBS + CloudWatch → Boto3 scanner → JSON report → recommendation service → Flask dashboard. Review requests are written to a local JSON Lines audit log; no AWS mutation is performed.

## Limitations / next improvements
- CloudWatch CPU averages are based on available hourly datapoints over seven days; instances with no datapoints are skipped.
- Add memory and disk metrics only with an installed/working CloudWatch agent.
- Add durable approval storage, authenticated users, SNS/email notifications and scheduled scans before production use.
- Add AWS Budgets or billing data integration separately, after reviewing service pricing and permissions.
