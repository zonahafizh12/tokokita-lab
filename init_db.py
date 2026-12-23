import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "tokokita.db")

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT,
            email TEXT,
            phone TEXT,
            address TEXT,
            role TEXT DEFAULT 'customer',
            points INTEGER DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price INTEGER,
            stock INTEGER
        )
    """)

    cur.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product_name TEXT,
            total INTEGER,
            status TEXT,
            shipping_note TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            username TEXT,
            comment TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            message TEXT
        )
    """)

    # Intentionally weak / plaintext passwords (lab only)
    users = [
        ("admin", "admin123", "Administrator Toko", "admin@tokokita.local", "0812-0000-0001", "Kantor Pusat TokoKita, Jakarta", "admin", 0),
        ("budi", "budi123", "Budi Santoso", "budi@mail.local", "0812-1111-2222", "Jl. Melati No. 5, Bandung", "customer", 1200),
        ("siti", "siti123", "Siti Rahma", "siti@mail.local", "0812-3333-4444", "Jl. Kenanga No. 9, Surabaya", "customer", 800),
        ("andi", "andi123", "Andi Wijaya", "andi@mail.local", "0812-5555-6666", "Jl. Mawar No. 2, Yogyakarta", "customer", 2100),
    ]
    cur.executemany(
        "INSERT INTO users (username, password, full_name, email, phone, address, role, points) VALUES (?,?,?,?,?,?,?,?)",
        users,
    )

    products = [
        ("Keyboard Mekanik RGB", "Keyboard gaming dengan switch biru dan lampu RGB", 450000, 25),
        ("Mouse Wireless Silent", "Mouse tanpa kabel dengan klik senyap", 150000, 60),
        ("Monitor 24 inch IPS", "Monitor layar lebar resolusi Full HD", 1850000, 10),
        ("Headset Gaming", "Headset dengan mic noise cancelling", 320000, 15),
        ("Webcam HD 1080p", "Webcam untuk meeting dan streaming", 275000, 8),
    ]
    cur.executemany(
        "INSERT INTO products (name, description, price, stock) VALUES (?,?,?,?)",
        products,
    )

    orders = [
        (2, "Keyboard Mekanik RGB", 450000, "Dikirim", "Titip ke satpam jika tidak ada orang. Kode pintu pagar: 4521"),
        (3, "Mouse Wireless Silent", 150000, "Diproses", "Hubungi 0812-3333-4444 sebelum kirim"),
        (4, "Monitor 24 inch IPS", 1850000, "Selesai", "Paket pernah hilang di alamat ini, tolong pastikan diterima langsung"),
    ]
    cur.executemany(
        "INSERT INTO orders (user_id, product_name, total, status, shipping_note) VALUES (?,?,?,?,?)",
        orders,
    )

    reviews = [
        (1, "budi", "Enak dipakai, lampu RGB-nya keren!"),
        (1, "siti", "Lumayan, agak berisik switch-nya."),
    ]
    cur.executemany(
        "INSERT INTO reviews (product_id, username, comment) VALUES (?,?,?)",
        reviews,
    )

    conn.commit()
    conn.close()
    print("Database tokokita.db berhasil dibuat di", DB_PATH)


if __name__ == "__main__":
    init_db()
