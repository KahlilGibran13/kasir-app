# KasirPro — Sistem Kasir Django

## Instalasi

```bash
# 1. Buat virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 2. Install dependensi
pip install django pillow

# 3. Migrasi database
python manage.py makemigrations
python manage.py migrate

# 4. Buat data awal (kategori, menu, user)
python manage.py shell < seed.py   # atau jalankan isi seed manual

# 5. Jalankan server
python manage.py runserver
```

Buka: http://127.0.0.1:8000

## Akun Default

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | admin    | admin123  |
| Kasir | kasir1   | kasir123  |

## Fitur

### Admin (Owner)
- Dashboard: total pendapatan, transaksi hari ini, grafik 7 hari, menu terlaris
- Kelola Menu: tambah, edit, hapus menu (dengan upload gambar)
- Laporan Transaksi: semua riwayat transaksi

### Kasir
- Point of Sale: tampilan menu dengan filter kategori & pencarian
- Keranjang belanja: tambah, kurangi, hapus item
- Hitung kembalian otomatis + tombol nominal cepat
- Simpan transaksi & cetak struk

## Struktur Proyek

```
kasir/
├── core/
│   ├── models.py      # Kategori, Menu, Transaksi, ItemTransaksi
│   ├── views.py       # Semua view (admin & kasir)
│   ├── urls.py        # URL routing
│   └── admin.py       # Django admin config
├── templates/core/
│   ├── base.html      # Layout utama + sidebar
│   ├── login.html     # Halaman login
│   ├── admin_dashboard.html
│   ├── kelola_menu.html
│   ├── form_menu.html
│   ├── laporan.html
│   ├── kasir_pos.html # POS interface
│   └── struk.html     # Struk transaksi (printable)
├── kasir_project/
│   ├── settings.py
│   └── urls.py
└── media/             # Upload gambar menu
```

## Cara Membuat User Kasir Baru

```python
# Via Django shell
python manage.py shell

from django.contrib.auth.models import User, Group
kasir_group = Group.objects.get(name='Kasir')
user = User.objects.create_user('kasir2', password='password123')
user.groups.add(kasir_group)
```
