from backend.services.report_store import create_recommendations


def test_create_recommendations():
    report = {
        "ebs_findings": [{"resource_id": "vol-123", "resource_type": "EBS", "finding": "Unattached EBS volume"}],
        "cpu_findings": [{"resource_id": "i-123", "resource_type": "EC2", "finding": "Low average CPU utilization"}]
    }
    result = create_recommendations(report)
    assert len(result) == 2
    assert result[0]["resource_id"] == "vol-123"
    assert result[1]["resource_id"] == "i-123"
