from core.models import Kategori  # Pastikan 'core' adalah nama app kamu

# Tambah kategori baru
k, created = Kategori.objects.get_or_create(
    nama="Frozen Food", 
    defaults={'icon': '🧊'}
)

if created:
    print("✅ Kategori 'Frozen Food' berhasil ditambahkan!")
else:
    print("ℹ️ Kategori sudah ada di database.")