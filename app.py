import os

from flask import Flask, render_template, jsonify, request

import config
from services.prayer_time import load_prayer_times, get_today_times, get_next_prayer, is_prayer_time_now
from services.content_manager import get_event_images

app = Flask(__name__)

# Load prayer data once at startup
prayer_data = load_prayer_times()


@app.route("/")
def kiosk():
    bg_url = None
    if config.ENABLE_BACKGROUND_IMAGE:
        for name in ("background.jpg", "background.png"):
            bg_path = os.path.join(config.BACKGROUND_IMAGE_DIR, name)
            if os.path.exists(bg_path):
                mtime = int(os.path.getmtime(bg_path))
                bg_url = f"/static/content/background/{name}?v={mtime}"
                break

    return render_template("kiosk.html",
        musollah_name=config.MUSOLLAH_NAME,
        template=config.TEMPLATE,
        enable_ticker=config.ENABLE_TICKER,
        background_url=bg_url,
    )


@app.route("/waktu_solat")
def waktu_solat():
    solat = request.args.get("solat", "")
    return render_template("waktu_solat/index.html",
        musollah_name=config.MUSOLLAH_NAME,
        template=config.TEMPLATE,
        solat=solat,
        masuk_duration_minutes=config.MASUK_DURATION_MINUTES,
        iqomah_duration_minutes=config.IQOMAH_DURATION_MINUTES,
        solat_duration_minutes=config.SOLAT_DURATION_MINUTES,
    )


@app.route("/solat_jumaat")
def solat_jumaat():
    return render_template("waktu_solat/solat_jumaat.html",
        musollah_name=config.MUSOLLAH_NAME,
        template=config.TEMPLATE,
        masuk_duration_minutes=config.MASUK_DURATION_MINUTES,
        iqomah_duration_minutes=config.IQOMAH_DURATION_MINUTES,
        solat_duration_minutes=config.SOLAT_DURATION_MINUTES,
    )


@app.route("/api/prayer-times")
def api_prayer_times():
    """Return today's prayer times."""
    today_times = get_today_times(prayer_data)
    if not today_times:
        return jsonify({"error": "No prayer data for today"}), 404

    next_prayer, next_time = get_next_prayer(today_times)
    alert_active, alert_prayer = is_prayer_time_now(today_times)

    return jsonify({
        "times": today_times,
        "next_prayer": next_prayer,
        "next_time": next_time,
        "alert_active": alert_active,
        "alert_prayer": alert_prayer,
    })


@app.route("/api/events")
def api_events():
    """Return list of event image URLs."""
    images = get_event_images()
    urls = [f"/static/content/events/{img}" for img in images]
    return jsonify({"images": urls})


@app.route("/api/config")
def api_config():
    """Return display config for frontend."""
    return jsonify({
        "rotation_seconds": config.PAGE_ROTATION_SECONDS,
        "masuk_duration_seconds": config.MASUK_DURATION_SECONDS,
        "countdown_duration_seconds": config.COUNTDOWN_DURATION_SECONDS,
        "jemaah_duration_seconds": config.JEMAAH_DURATION_SECONDS,
        "musollah_name": config.MUSOLLAH_NAME,
        "enable_event_rotation": config.ENABLE_EVENT_ROTATION,
        "enable_aktiviti_calendar": config.ENABLE_AKTIVITI_CALENDAR,
        "enable_ticker": config.ENABLE_TICKER,
        "template": config.TEMPLATE,
    })


@app.route("/api/test-alert/<prayer>")
def test_alert(prayer):
    """Test endpoint - triggers prayer alert. Usage: /api/test-alert/zohor"""
    return jsonify({
        "times": get_today_times(prayer_data) or {},
        "next_prayer": prayer,
        "next_time": "00:00",
        "alert_active": True,
        "alert_prayer": prayer,
    })


if __name__ == "__main__":
    app.run(host=config.HOST, port=config.PORT, debug=False)
