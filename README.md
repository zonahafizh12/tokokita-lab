# TokoKita - Lab VA/PT (Sengaja Rentan)

TokoKita adalah aplikasi toko online sederhana yang **sengaja dibuat rentan**
untuk latihan VA/PT internal. Ada backend asli (Flask + SQLite), jadi semua
tool standar bisa dipakai: Nmap, WhatWeb, Gobuster, Nikto, OWASP ZAP, Burp
Suite, SQLMap, dan Hydra/Burp Intruder.

**JANGAN deploy ke internet publik.** Jalankan hanya di jaringan lab
tertutup (laptop instruktur di jaringan yang sama dengan peserta, atau VM lab).

## Cara menjalankan

1. Install Python 3 (biasanya sudah ada di Kali).
2. Install dependency:
   ```
   pip install -r requirements.txt
   ```
3. Buat database awal (hanya perlu sekali, atau setiap mau reset data ke kondisi awal):
   ```
   python3 init_db.py
   ```
4. Jalankan aplikasi:
   ```
   python3 app.py
   ```
5. Aplikasi akan berjalan di `http://0.0.0.0:5000`, bisa diakses dari komputer
   lain di jaringan yang sama lewat `http://<IP-laptop-instruktur>:5000`.
   Cek IP laptop instruktur dengan `ip a` atau `ifconfig`.

## Reset data

Setiap kali ingin mengembalikan data ke kondisi awal (misal setelah data
rusak karena SQL Injection atau brute force), jalankan ulang:
```
python3 init_db.py
```
lalu restart `app.py`.

## Akun bawaan (untuk login normal, bukan untuk di-bypass)

| Username | Password  | Role     |
|----------|-----------|----------|
| admin    | admin123  | admin    |
| budi     | budi123   | customer |
| siti     | siti123   | customer |
| andi     | andi123   | customer |

## Daftar celah (untuk instruktur)

1. SQL Injection - bypass login (`/login`)
2. SQL Injection - UNION-based data extraction (`/search?q=`)
3. Reflected XSS (`/search?q=`)
4. Stored XSS (ulasan produk, `/product/<id>/review`)
5. IDOR (`/order/<id>`)
6. Open Redirect (`/goto?url=`)
7. CSRF (`/redeem?points=`, state-changing lewat GET)
8. HTML Injection (`/contact`)
9. Broken Access Control via cookie tampering (`/admin`, cookie `role`)
10. Sensitive Data Exposure (password plaintext + API key di `/admin`)
11. Broken Authentication / Brute Force (`/login`, tanpa rate limit)

Semua celah ini sudah diuji berjalan dengan Nmap, WhatWeb, Gobuster, Nikto,
SQLMap, dan Hydra sebelum dikirim. Panduan langkah demi langkah ada di
dokumen "Panduan Hands-On Lab TokoKita" terpisah.
