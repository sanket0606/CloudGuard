# CloudGuard – AWS Cloud Cost Governance

**CloudGuard** is a Python-based AWS cloud governance and cost-monitoring application designed to help identify potentially unused AWS resources, monitor infrastructure utilization, and improve cloud cost visibility.

It uses AWS APIs through Boto3 to collect infrastructure information and presents actionable recommendations through a Flask dashboard.

## Problem Statement

AWS resources can continue consuming costs even when they are underutilized or no longer required. Organizations need better visibility into resource utilization and potential cost-saving opportunities.

CloudGuard helps address this problem by:
- Identifying unattached EBS volumes.
- Monitoring EC2 CPU utilization.
- Retrieving month-to-date AWS costs.
- Generating resource optimization recommendations.
- Maintaining an audit log of review requests.

## Architecture

```text
          AWS Cloud
              |
       IAM EC2 Role
              |
       Python + Boto3
              |
     -------------------
     |        |        |
    EC2      EBS    CloudWatch
     |        |        |
     -------------------
              |
        Cost Explorer
              |
       AWS Scanner
              |
     Recommendation Engine
              |
        Flask Dashboard
              |
        Docker Container
              |
       Jenkins Pipeline
```

## Technologies Used

| Technology | Purpose |
|---|---|
| AWS EC2 | Application hosting |
| AWS IAM | Secure role-based access |
| AWS EBS | Storage resource inventory |
| AWS CloudWatch | CPU utilization monitoring |
| AWS Cost Explorer | Cost visibility |
| Python | Backend development |
| Boto3 | AWS API integration |
| Flask | Web dashboard |
| Docker | Application containerization |
| Jenkins | CI/CD automation |
| Git & GitHub | Version control |
| Pytest | Automated testing |

## Key Features

- **EC2 Inventory:** Collects EC2 instance information.
- **EBS Monitoring:** Identifies unattached EBS volumes.
- **CPU Monitoring:** Retrieves EC2 CPU utilization metrics.
- **Cost Monitoring:** Retrieves month-to-date AWS costs.
- **Recommendations:** Generates potential optimization recommendations.
- **Audit Logging:** Records review requests.
- **Dashboard:** Displays collected infrastructure information.

## Security

- Uses an EC2 IAM role instead of hardcoded AWS credentials.
- Follows least-privilege IAM permissions for required read operations.
- Does not automatically delete or stop AWS resources.
- Restricts dashboard and Jenkins access through security group rules.

## CI/CD Pipeline

Jenkins automates the following stages:

1. Checkout source code from GitHub.
2. Install Python dependencies.
3. Execute automated tests using Pytest.
4. Build the Docker image.

**Deployment automation is currently under development.**

## Project Structure

```text
CloudGuard/
├── backend/
│   ├── scanner/
│   └── services/
├── dashboard/
│   ├── app.py
│   └── templates/
├── tests/
├── reports/
├── logs/
├── Dockerfile
├── docker-compose.yml
├── Jenkinsfile
├── requirements.txt
├── .gitignore
└── README.md
```

## Future Enhancements

- Automated cost anomaly detection.
- AWS budget alerts and notifications.
- Historical cost analysis.
- Resource approval workflows.
- Automated deployment through Jenkins.
- Enhanced dashboard visualizations.

## Project Objective

The objective of CloudGuard is to demonstrate practical knowledge of AWS infrastructure monitoring, cloud cost governance, Python automation, containerization, and CI/CD practices.

**Note:** CloudGuard provides monitoring and recommendations. It does not automatically modify or delete AWS resources.
