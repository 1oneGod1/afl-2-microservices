import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
auth_url = os.environ["AUTH_URL"]
instance_name = os.environ["INSTANCE_NAME"]


def call_auth(path, data):
    api_request = Request(
        f"{auth_url}/{path}",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(api_request, timeout=10) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        if error.code in (400, 401, 409):
            return error.code, json.load(error)
    except (URLError, TimeoutError):
        pass

    return 503, {"error": "Layanan autentikasi belum bisa diakses."}


@app.get("/")
def home():
    return redirect(url_for("dashboard" if "username" in session else "login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("index.html", page="register")

    status, result = call_auth("register", request.form.to_dict())
    if status == 201:
        return redirect(url_for("login", registered="1"))
    return render_template("index.html", page="register", error=result["error"]), status


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("index.html", page="login")

    status, result = call_auth("login", request.form.to_dict())
    if status == 200:
        session.clear()
        session["username"] = result["username"]
        return redirect(url_for("dashboard"))
    return render_template("index.html", page="login", error=result["error"]), status


@app.get("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    return render_template(
        "index.html", page="dashboard",
        username=session["username"], instance=instance_name,
    )


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))