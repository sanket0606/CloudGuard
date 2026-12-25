import os
from flask import Flask, render_template, redirect, url_for, flash
from dotenv import load_dotenv
from backend.scanner.aws_scanner import run_scan
from backend.services.report_store import save_report, load_report, create_recommendations
from backend.services.audit import log_event

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "local-development-key")


@app.route("/")
def home():
    report = load_report()
    recommendations = create_recommendations(report) if report else []
    return render_template("index.html", report=report, recommendations=recommendations)


@app.post("/scan")
def scan():
    try:
        report = run_scan(os.getenv("AWS_REGION", "us-east-1"))
        save_report(report)
        log_event("scan_completed", report.get("summary", {}))
        flash("AWS scan completed and report saved.", "success")
    except Exception as exc:
        log_event("scan_failed", {"error": str(exc)})
        flash(f"Scan failed: {exc}", "danger")
    return redirect(url_for("home"))


@app.post("/approval/<resource_id>")
def request_approval(resource_id):
    # This records a review request only. It never deletes or modifies AWS resources.
    log_event("manual_review_requested", {"resource_id": resource_id})
    flash(f"Review request recorded for {resource_id}. No AWS action was taken.", "info")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", "5001")),
        debug=False
    )
