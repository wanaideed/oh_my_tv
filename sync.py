"""Startup content sync: compare the remote version, fetch new posters if different.

Uses plain HTTP and only the standard library. Run once before Flask starts.
"""
import json
import os
import shutil
import time
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

BASE = Path(__file__).parent
CONFIG_FILE = BASE / "config.json"
CONFIG_EXAMPLE = BASE / "config.example.json"
DATA_DIR = BASE / "data"
CONTENT_FILE = DATA_DIR / "content.json"
POSTER_DIR = DATA_DIR / "posters"


def load_config():
    if not CONFIG_FILE.exists():
        shutil.copy(CONFIG_EXAMPLE, CONFIG_FILE)
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))


def load_content():
    try:
        return json.loads(CONTENT_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"version": None, "posters": []}


def fetch_remote(url, wait_seconds):
    """Fetch the remote manifest, retrying while the network comes up."""
    deadline = time.monotonic() + wait_seconds
    while True:
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as error:
            if time.monotonic() >= deadline:
                print("sync: cannot reach %s (%s)" % (url, error))
                return None
            time.sleep(3)


def safe_name(name):
    if not name or name.startswith(".") or name != os.path.basename(name) or "\\" in name:
        raise ValueError("bad poster file name: %r" % name)
    return name


def sync():
    config = load_config()
    url = config["manifest_url"]
    remote = fetch_remote(url, config.get("network_wait_seconds", 30))
    if remote is None:
        return

    local = load_content()
    names = [safe_name(poster["file"]) for poster in remote["posters"]]
    if remote["version"] == local["version"] and all(
        (POSTER_DIR / name).exists() for name in names
    ):
        print("sync: version %s is up to date" % local["version"])
        return

    POSTER_DIR.mkdir(parents=True, exist_ok=True)
    for poster, name in zip(remote["posters"], names):
        target = POSTER_DIR / name
        if target.exists():
            continue
        temp = POSTER_DIR / (name + ".tmp")
        with urllib.request.urlopen(urljoin(url, poster["url"]), timeout=30) as response:
            with open(temp, "wb") as output:
                shutil.copyfileobj(response, output)
        os.replace(temp, target)
        print("sync: downloaded %s" % name)

    # Save the new content list only after every download succeeded.
    temp = DATA_DIR / "content.json.tmp"
    temp.write_text(
        json.dumps({"version": remote["version"], "posters": names}, indent=2),
        encoding="utf-8",
    )
    os.replace(temp, CONTENT_FILE)

    for path in POSTER_DIR.iterdir():
        if path.name not in names:
            path.unlink()
            print("sync: removed %s" % path.name)

    print("sync: version %s -> %s" % (local["version"], remote["version"]))


def run():
    """Never raise: the display must start even when the sync fails."""
    try:
        sync()
    except Exception as error:
        print("sync: failed, keeping current content (%s)" % error)


if __name__ == "__main__":
    run()
