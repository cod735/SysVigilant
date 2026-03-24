# ============================================================
# SysVigilant — REST API
# Exposes endpoints for ShieldLog SIEM integration
# ============================================================

from flask import Flask, jsonify, request
import threading
import config
from utils.logger import get_logger
from database.alerts import (
    get_all_alerts, get_alert_by_id,
    get_alerts_by_severity, get_today_count,
    get_total_count, acknowledge_alert
)
from database.baseline_db import (
    get_all, get_total_count as get_baseline_count,
    trust_file, delete_file
)
from core.baseline import build_baseline

log = get_logger("api")

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False


# ── Health check ─────────────────────────────────────────────
@app.route("/api/status", methods=["GET"])
def status():
    return jsonify({
        "app":          config.APP_NAME,
        "version":      config.APP_VERSION,
        "author":       config.APP_AUTHOR,
        "status":       "running",
        "total_alerts": get_total_count(),
        "alerts_today": get_today_count(),
        "files_watched": get_baseline_count(),
    })


# ── Alerts ───────────────────────────────────────────────────
@app.route("/api/alerts", methods=["GET"])
def alerts():
    limit    = request.args.get("limit", 100, type=int)
    severity = request.args.get("severity", None)

    if severity:
        data = get_alerts_by_severity(severity.upper())
    else:
        data = get_all_alerts(limit=limit)

    return jsonify({
        "count":  len(data),
        "alerts": data
    })


@app.route("/api/alerts/<int:alert_id>", methods=["GET"])
def alert_detail(alert_id):
    alert = get_alert_by_id(alert_id)
    if not alert:
        return jsonify({"error": "Alert not found"}), 404
    return jsonify(alert)


@app.route("/api/alerts/<int:alert_id>/acknowledge", methods=["POST"])
def ack_alert(alert_id):
    acknowledge_alert(alert_id)
    return jsonify({"success": True, "alert_id": alert_id})


# ── Baseline ─────────────────────────────────────────────────
@app.route("/api/baseline", methods=["GET"])
def baseline():
    data = get_all()
    return jsonify({
        "count": len(data),
        "files": data
    })


@app.route("/api/baseline/trust", methods=["POST"])
def trust():
    filepath = request.json.get("filepath", "")
    if not filepath:
        return jsonify({"error": "filepath required"}), 400
    trust_file(filepath)
    return jsonify({"success": True, "filepath": filepath})


@app.route("/api/baseline/remove", methods=["POST"])
def remove():
    filepath = request.json.get("filepath", "")
    if not filepath:
        return jsonify({"error": "filepath required"}), 400
    delete_file(filepath)
    return jsonify({"success": True, "filepath": filepath})


@app.route("/api/baseline/rebuild", methods=["POST"])
def rebuild():
    def run():
        build_baseline()
    threading.Thread(target=run, daemon=True).start()
    return jsonify({"success": True, "message": "Baseline rebuild started"})


# ── Summary ──────────────────────────────────────────────────
@app.route("/api/summary", methods=["GET"])
def summary():
    return jsonify({
        "total_alerts":   get_total_count(),
        "alerts_today":   get_today_count(),
        "critical":       len(get_alerts_by_severity("CRITICAL")),
        "high":           len(get_alerts_by_severity("HIGH")),
        "medium":         len(get_alerts_by_severity("MEDIUM")),
        "low":            len(get_alerts_by_severity("LOW")),
        "files_watched":  get_baseline_count(),
    })


def start_api():
    """Start Flask API in background thread."""
    if not config.API_ENABLED:
        log.info("API disabled in config")
        return

    thread = threading.Thread(
        target=lambda: app.run(
            host=config.API_HOST,
            port=config.API_PORT,
            debug=False,
            use_reloader=False,
        ),
        daemon=True,
        name="FlaskAPI"
    )
    thread.start()
    log.info(f"REST API started — http://{config.API_HOST}:{config.API_PORT}")