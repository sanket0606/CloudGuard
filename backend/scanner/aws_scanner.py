import boto3
from datetime import datetime, timedelta, timezone, date
from botocore.exceptions import BotoCoreError, ClientError


def scan_ebs(ec2):
    findings = []
    paginator = ec2.get_paginator("describe_volumes")

    for page in paginator.paginate(
        Filters=[{"Name": "status", "Values": ["available"]}]
    ):
        for volume in page.get("Volumes", []):
            findings.append({
                "resource_id": volume["VolumeId"],
                "resource_type": "EBS",
                "size_gib": volume["Size"],
                "volume_type": volume["VolumeType"],
                "state": volume["State"],
                "created": volume["CreateTime"].isoformat(),
                "tags": volume.get("Tags", []),
                "finding": "Unattached EBS volume",
                "recommendation": "Verify owner, data retention and backups before deciding whether to retain or remove it."
            })

    return findings


def scan_ec2(ec2):
    instances = []
    paginator = ec2.get_paginator("describe_instances")

    for page in paginator.paginate():
        for reservation in page.get("Reservations", []):
            for item in reservation.get("Instances", []):
                instances.append({
                    "instance_id": item["InstanceId"],
                    "instance_type": item["InstanceType"],
                    "state": item["State"]["Name"],
                    "launch_time": item["LaunchTime"].isoformat(),
                    "tags": item.get("Tags", [])
                })

    return instances


def scan_cpu(cloudwatch, instances, days=7):
    findings = []
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)

    for instance in instances:
        if instance["state"] != "running":
            continue

        response = cloudwatch.get_metric_statistics(
            Namespace="AWS/EC2",
            MetricName="CPUUtilization",
            Dimensions=[{
                "Name": "InstanceId",
                "Value": instance["instance_id"]
            }],
            StartTime=start,
            EndTime=end,
            Period=3600,
            Statistics=["Average"]
        )

        points = response.get("Datapoints", [])

        if not points:
            continue

        average = sum(p["Average"] for p in points) / len(points)

        if average < 10:
            findings.append({
                "resource_id": instance["instance_id"],
                "resource_type": "EC2",
                "average_cpu": round(average, 2),
                "datapoints": len(points),
                "finding": "Low average CPU utilization",
                "recommendation": "Review CPU, memory, network, disk and workload patterns before considering rightsizing."
            })

    return findings


def scan_monthly_cost():
    try:
        client = boto3.client("ce", region_name="us-east-1")

        today = date.today()
        start = today.replace(day=1)
        end = today + timedelta(days=1)

        response = client.get_cost_and_usage(
            TimePeriod={
                "Start": start.isoformat(),
                "End": end.isoformat()
            },
            Granularity="MONTHLY",
            Metrics=["UnblendedCost"]
        )

        results = response.get("ResultsByTime", [])

        if not results:
            return {"status": "no_data"}

        amount = sum(
            float(item["Total"]["UnblendedCost"]["Amount"])
            for item in results
        )

        unit = results[0]["Total"]["UnblendedCost"]["Unit"]

        return {
            "status": "success",
            "month": start.strftime("%B %Y"),
            "amount": round(amount, 2),
            "currency": unit
        }

    except (ClientError, BotoCoreError) as exc:
        return {
            "status": "unavailable",
            "error": str(exc)
        }


def run_scan(region=None):
    session = boto3.Session(region_name=region)
    ec2 = session.client("ec2")
    cloudwatch = session.client("cloudwatch")

    try:
        ebs_findings = scan_ebs(ec2)
        instances = scan_ec2(ec2)
        cpu_findings = scan_cpu(cloudwatch, instances)
        monthly_cost = scan_monthly_cost()

        return {
            "project": "CloudGuard",
            "scan_time": datetime.now(timezone.utc).isoformat(),
            "region": session.region_name,
            "ec2_instances": instances,
            "ebs_findings": ebs_findings,
            "cpu_findings": cpu_findings,
            "monthly_cost": monthly_cost,
            "summary": {
                "total_instances": len(instances),
                "running_instances": sum(
                    x["state"] == "running" for x in instances
                ),
                "stopped_instances": sum(
                    x["state"] == "stopped" for x in instances
                ),
                "unattached_volumes": len(ebs_findings),
                "low_cpu_instances": len(cpu_findings)
            }
        }

    except (ClientError, BotoCoreError) as exc:
        raise RuntimeError(f"AWS scan failed: {exc}") from exc
