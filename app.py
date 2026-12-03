import json
from pathlib import Path

from flask import Flask, render_template, send_from_directory

import sync

MANIFEST_FILE = Path(__file__).parent / "manifest.json"

app = Flask(__name__)


def app_version():
    return json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))["version"]


@app.route("/")
def index():
    content = sync.load_content()
    return render_template(
        "index.html",
        version=app_version(),
        posters=["/posters/" + name for name in content["posters"]],
        slide_seconds=sync.load_config().get("slide_seconds", 10),
    )


@app.route("/posters/<name>")
def poster(name):
    return send_from_directory(sync.POSTER_DIR, name, max_age=86400)


if __name__ == "__main__":
    sync.run()
    app.run(host="127.0.0.1", port=5000)
