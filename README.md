# AFL-2 Microservices Development

Aplikasi ini menyediakan halaman daftar, login, dan dashboard yang menampilkan username pengguna. Lima layanan dijalankan dengan Docker Compose dan aplikasi diakses dari Windows melalui NGINX.

```mermaid
flowchart LR
    Browser --> NGINX
    NGINX --> web1
    NGINX --> web2
    web1 --> auth
    web2 --> auth
    auth --> MySQL
    MySQL --> Volume[mysql_data]
```

| Layanan | Peran |
| --- | --- |
| `nginx` | Menerima permintaan di port host `8083` dan membaginya ke `web1` dan `web2` dengan round-robin. |
| `web1` dan `web2` | Menampilkan formulir dan dashboard. Keduanya memakai image `afl2-web:local` dan kunci sesi Flask yang sama. |
| `auth` | Menangani registrasi serta memverifikasi login. Password akun disimpan sebagai hash di MySQL. |
| `db` | Menyimpan tabel `users` di MySQL 8.4 pada volume `mysql_data`. |

Layanan berkomunikasi melalui jaringan bridge `afl2_net`. Compose menerbitkan port NGINX ke `127.0.0.1:8083`. Folder `web` dan `auth` masing-masing memiliki Dockerfile.

## Menjalankan aplikasi

1. Buka Docker Desktop dan tunggu hingga engine siap.
2. Pada salinan proyek yang baru, buat `.env` dari `.env.example`. Ganti ketiga nilai contoh dengan nilai lokal. Untuk membuat kunci sesi, jalankan `[guid]::NewGuid().ToString("N")` di PowerShell. File `.env` diabaikan Git.
3. Dari folder proyek, jalankan perintah berikut. Build `web1` membuat image lokal yang juga dipakai `web2`.

```powershell
Copy-Item .env.example .env
# Isi nilai lokal di .env sebelum melanjutkan.
docker compose config --quiet
docker compose build auth web1
docker compose up -d
docker compose ps
```

Buka [aplikasi AFL-2](http://127.0.0.1:8083). Pada startup pertama, MySQL membuat tabel melalui `db/init.sql`. Tunggu inisialisasi selesai sebelum mencoba registrasi.

## Pengujian

| Pengujian | Cara menguji | Hasil yang diamati |
| --- | --- | --- |
| Koneksi auth ke database | Jalankan pengecekan `/health` pada container `auth` dengan perintah di bawah tabel. | HTTP 200, `database: connected`. |
| Registrasi | Buka **Daftar akun**, masukkan username baru dan password dengan konfirmasi yang sama. | API mengembalikan HTTP 201. Browser menampilkan pesan registrasi berhasil. |
| Login valid | Masuk dengan akun yang sudah dibuat. | HTTP 200 dan username tampil di dashboard. |
| Login gagal | Masukkan username yang sudah terdaftar dengan password yang salah. | HTTP 401 dan pesan bahwa username atau password salah. |
| Load balancing | Saat sudah login, muat ulang dashboard melalui alamat NGINX beberapa kali. | Penanda `web1` dan `web2` berganti pada alamat yang sama, sementara username tetap tampil. |
| Persistensi akun | Keluar, jalankan `docker compose down`, cek volume, lalu jalankan `docker compose up -d` dan login ulang dengan akun lama. | Container dibuat ulang, volume tetap tersedia, dan akun yang sudah terdaftar bisa dipakai lagi. |

```powershell
docker compose exec -T auth python -c "import urllib.request; r = urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=10); print(r.status, r.read().decode())"
docker volume ls --filter "name=afl-2_mysql_data"
```

Nama volume lengkap mengikuti nama proyek Compose. Pada pengujian di folder `AFL-2`, namanya `afl-2_mysql_data`.
