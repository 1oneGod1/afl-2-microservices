import os

import mysql.connector
from flask import Flask, jsonify, request
from mysql.connector import IntegrityError, errorcode
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)


def connect_db():
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
    )


@app.get("/health")
def health():
    with connect_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM users LIMIT 1")
            cursor.fetchone()

    return jsonify(status="ok", database="connected")


@app.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Kirim data registrasi dalam format JSON."), 400

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not 1 <= len(username.strip()) <= 80:
        return jsonify(error="Username harus berisi 1 sampai 80 karakter."), 400

    if not isinstance(password, str) or not password:
        return jsonify(error="Password wajib diisi."), 400

    if password != data.get("confirm_password"):
        return jsonify(error="Konfirmasi password tidak cocok."), 400

    username = username.strip()

    try:
        with connect_db() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (username, generate_password_hash(password)),
                )
            connection.commit()
    except IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            return jsonify(error="Username sudah dipakai."), 409
        raise

    return jsonify(message="Registrasi berhasil", username=username), 201

@app.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Kirim data login dalam format JSON."), 400

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify(error="Username dan password wajib diisi."), 400

    with connect_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT username, password_hash FROM users WHERE username = %s",
                (username.strip(),),
            )
            user = cursor.fetchone()

    if user is None or not check_password_hash(user[1], password):
        return jsonify(error="Username atau password salah."), 401

    return jsonify(message="Login berhasil", username=user[0])