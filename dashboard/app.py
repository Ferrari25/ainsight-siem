import json
import redis
import os
from flask import Flask, render_template, jsonify, request
from datetime import datetime

app = Flask(__name__)

r = redis.Redis(host='localhost', port=6379, decode_responses=True)
REPORTS_DIR = os.getenv("REPORTS_DIR", "../app/reports")

def get_reports():
    reports = []
    try:
        for filename in sorted(os.listdir(REPORTS_DIR), reverse=True):
            if filename.startswith("report_") and filename.endswith(".json"):
                with open(os.path.join(REPORTS_DIR, filename)) as f:
                    report = json.load(f)
                    report["filename"] = filename
                    reports.append(report)
    except Exception as e:
        print(f"Error leyendo reportes: {e}")
    return reports

@app.route("/")
def index():
    reports = get_reports()
    return render_template("supervisor.html", reports=reports)

@app.route("/api/reports")
def api_reports():
    return jsonify(get_reports())

@app.route("/api/approve", methods=["POST"])
def approve():
    data = request.json
    filename = data.get("filename")
    action = data.get("action")  # "approve" o "reject"
    
    filepath = os.path.join(REPORTS_DIR, filename)
    with open(filepath) as f:
        report = json.load(f)
    
    report["decision"] = action
    report["decision_time"] = datetime.utcnow().isoformat()
    
    with open(filepath, "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return jsonify({"status": "ok", "decision": action})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)