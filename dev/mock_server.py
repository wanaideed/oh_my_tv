"""Local stand-in for emusollah.com, for testing the sync on a PC.

  python dev/mock_server.py

Serves dev/mock/manifest.json at http://localhost:5001/version and the files
in dev/mock/posters/ at /posters/<name>. To simulate an upload: add an image
to dev/mock/posters/, list it in manifest.json and change the version.
"""
import struct
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MOCK = Path(__file__).parent / "mock"
POSTERS = MOCK / "posters"
SAMPLES = {"s.png": (30, 110, 70), "x.png": (30, 70, 130), "z.png": (130, 90, 30)}


def solid_png(width, height, rgb):
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    rows = (b"\x00" + bytes(rgb) * width) * height
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows, 9))
        + chunk(b"IEND", b"")
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/version":
            self.reply(MOCK / "manifest.json", "application/json")
        elif self.path.startswith("/posters/"):
            self.reply(POSTERS / Path(self.path).name, "image/png")
        else:
            self.send_error(404)

    def reply(self, path, content_type):
        if not path.is_file():
            self.send_error(404)
            return
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    POSTERS.mkdir(parents=True, exist_ok=True)
    for name, colour in SAMPLES.items():
        if not (POSTERS / name).exists():
            (POSTERS / name).write_bytes(solid_png(1920, 1080, colour))
    print("mock emusollah on http://localhost:5001/version (reachable from the LAN)")
    ThreadingHTTPServer(("0.0.0.0", 5001), Handler).serve_forever()
