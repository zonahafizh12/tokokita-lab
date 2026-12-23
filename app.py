"""
TokoKita - Lab VA/PT sengaja rentan (intentionally vulnerable).
HANYA untuk latihan internal di jaringan tertutup. JANGAN deploy ke internet publik.
"""

import os
import sqlite3
from flask import Flask, request, redirect, render_template, make_response, g

APP_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(APP_DIR, "tokokita.db")

app = Flask(__name__)

# API key payment gateway "bocor" sengaja ditaruh di kode untuk Celah 9
PAYMENT_GATEWAY_API_KEY = "sk_live_TOKOKITA_8f92a1c4e7b3"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def current_user():
    username = request.cookies.get("username")
    role = request.cookies.get("role")
    if not username:
        return None
    return {"username": username, "role": role}


@app.context_processor
def inject_user():
    return {"user": current_user()}


@app.route("/")
def home():
    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()
    return render_template("home.html", products=products)


# ---------------------------------------------------------------------------
# Celah 1: SQL Injection - Login Bypass
# Query dibangun dengan string formatting langsung, tanpa parameterized query.
# ---------------------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        db = get_db()
        # VULNERABLE: string formatting langsung ke SQL (SQL Injection)
        query = "SELECT * FROM users WHERE username = '%s' AND password = '%s'" % (
            username,
            password,
        )
        try:
            row = db.execute(query).fetchone()
        except sqlite3.Error:
            row = None

        if row:
            resp = make_response(redirect("/dashboard"))
            # VULNERABLE: identitas & role disimpan di cookie polos, tidak ditandatangani
            # server tidak pernah mengecek ulang role ini ke database (Celah 8)
            resp.set_cookie("username", row["username"])
            resp.set_cookie("role", row["role"])
            return resp
        else:
            error = "Username atau password salah."

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    resp = make_response(redirect("/"))
    resp.delete_cookie("username")
    resp.delete_cookie("role")
    return resp


@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect("/login")
    db = get_db()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id = (SELECT id FROM users WHERE username = ?)",
        (user["username"],),
    ).fetchall()
    return render_template("dashboard.html", orders=orders)


# ---------------------------------------------------------------------------
# Celah 2: Reflected XSS + SQL Injection kedua (UNION-based, lewat parameter GET)
# ---------------------------------------------------------------------------
@app.route("/search")
def search():
    q = request.args.get("q", "")
    results = []
    if q:
        db = get_db()
        # VULNERABLE: string formatting langsung ke SQL (SQL Injection, bisa UNION)
        query = "SELECT * FROM products WHERE name LIKE '%%%s%%'" % q
        try:
            results = db.execute(query).fetchall()
        except sqlite3.Error:
            results = []
    # VULNERABLE: nilai q dicetak ulang ke halaman tanpa escaping (Reflected XSS)
    return render_template("search.html", q=q, results=results)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if not product:
        return "Produk tidak ditemukan", 404
    reviews = db.execute(
        "SELECT * FROM reviews WHERE product_id = ?", (product_id,)
    ).fetchall()
    return render_template("product.html", product=product, reviews=reviews)


# ---------------------------------------------------------------------------
# Celah 3: Stored XSS lewat kolom review/komentar produk
# ---------------------------------------------------------------------------
@app.route("/product/<int:product_id>/review", methods=["POST"])
def add_review(product_id):
    username = request.form.get("username", "Anonim")
    comment = request.form.get("comment", "")
    db = get_db()
    # Disimpan apa adanya, tanpa sanitasi. Saat ditampilkan di product.html
    # komentar ini dirender dengan |safe sehingga tag HTML/JS ikut dieksekusi.
    db.execute(
        "INSERT INTO reviews (product_id, username, comment) VALUES (?, ?, ?)",
        (product_id, username, comment),
    )
    db.commit()
    return redirect(f"/product/{product_id}")


# ---------------------------------------------------------------------------
# Celah 4: IDOR - detail pesanan bisa dilihat siapa saja dengan menebak ID
# ---------------------------------------------------------------------------
@app.route("/order/<int:order_id>")
def order_detail(order_id):
    db = get_db()
    # VULNERABLE: tidak ada pengecekan apakah order ini milik user yang sedang login
    order = db.execute(
        """SELECT orders.*, users.full_name, users.phone, users.address
           FROM orders JOIN users ON orders.user_id = users.id
           WHERE orders.id = ?""",
        (order_id,),
    ).fetchone()
    if not order:
        return "Pesanan tidak ditemukan", 404
    return render_template("order.html", order=order)


# ---------------------------------------------------------------------------
# Celah 5: Open Redirect
# ---------------------------------------------------------------------------
@app.route("/goto")
def goto():
    url = request.args.get("url", "/")
    # VULNERABLE: redirect langsung tanpa validasi domain tujuan
    return redirect(url)


# ---------------------------------------------------------------------------
# Celah 6: CSRF - tukar poin reward lewat GET, tanpa token CSRF
# ---------------------------------------------------------------------------
@app.route("/redeem")
def redeem():
    user = current_user()
    points = request.args.get("points", "0")
    message = None
    if user:
        try:
            points_int = int(points)
        except ValueError:
            points_int = 0
        db = get_db()
        db.execute(
            "UPDATE users SET points = points - ? WHERE username = ? AND points >= ?",
            (points_int, user["username"], points_int),
        )
        db.commit()
        message = f"{points_int} poin berhasil ditukar jadi voucher."
    return render_template("redeem.html", message=message)


# ---------------------------------------------------------------------------
# Celah 7: HTML Injection lewat form kontak/feedback (reflected, tidak disimpan)
# ---------------------------------------------------------------------------
@app.route("/contact", methods=["GET", "POST"])
def contact():
    sent = False
    name = ""
    msg = ""
    if request.method == "POST":
        name = request.form.get("name", "")
        msg = request.form.get("message", "")
        sent = True
    return render_template("contact.html", sent=sent, name=name, msg=msg)


# ---------------------------------------------------------------------------
# Celah 8 & 9: Broken Access Control (role cookie bisa dipalsukan) +
# Sensitive Data Exposure (password polos, API key payment gateway)
# Halaman ini sengaja TIDAK ditautkan di menu navigasi (hidden, untuk Gobuster)
# ---------------------------------------------------------------------------
@app.route("/admin")
def admin_panel():
    role = request.cookies.get("role")
    # VULNERABLE: hanya percaya cookie dari browser, tidak dicek ulang ke database
    if role != "admin":
        return "Akses ditolak. Halaman ini khusus admin.", 403
    db = get_db()
    users = db.execute("SELECT * FROM users").fetchall()
    return render_template(
        "admin.html", users=users, api_key=PAYMENT_GATEWAY_API_KEY
    )


if not os.path.exists(DB_PATH):
    # Auto-buat database saat pertama kali dijalankan (berguna di hosting
    # seperti Render, yang tidak selalu bisa menjalankan perintah shell
    # terpisah sebelum start command).
    from init_db import init_db
    init_db()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
