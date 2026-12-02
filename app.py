from flask import Flask, render_template

VERSION = "1.0.0"

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html", version=VERSION)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
