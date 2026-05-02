from django.db import models
from django.contrib.auth.models import User


class Kategori(models.Model):
    nama = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, default='🍽️')

    def __str__(self):
        return self.nama

    class Meta:
        verbose_name_plural = "Kategori"


class Menu(models.Model):
    nama = models.CharField(max_length=200)
    harga = models.DecimalField(max_digits=10, decimal_places=0)
    kategori = models.ForeignKey(Kategori, on_delete=models.SET_NULL, null=True, blank=True)
    gambar = models.ImageField(upload_to='menu/', null=True, blank=True)
    tersedia = models.BooleanField(default=True)
    deskripsi = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nama

    class Meta:
        ordering = ['kategori', 'nama']


class Transaksi(models.Model):
    STATUS_CHOICES = [
        ('selesai', 'Selesai'),
        ('batal', 'Dibatalkan'),
    ]
    kasir = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    nomor_transaksi = models.CharField(max_length=20, unique=True)
    tanggal = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    bayar = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    kembalian = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='selesai')
    catatan = models.TextField(blank=True)

    def __str__(self):
        return self.nomor_transaksi

    class Meta:
        ordering = ['-tanggal']


class ItemTransaksi(models.Model):
    transaksi = models.ForeignKey(Transaksi, related_name='items', on_delete=models.CASCADE)
    menu = models.ForeignKey(Menu, on_delete=models.SET_NULL, null=True)
    nama_menu = models.CharField(max_length=200)
    harga_satuan = models.DecimalField(max_digits=10, decimal_places=0)
    jumlah = models.PositiveIntegerField(default=1)
    subtotal = models.DecimalField(max_digits=12, decimal_places=0)

    def save(self, *args, **kwargs):
        self.subtotal = self.harga_satuan * self.jumlah
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nama_menu} x{self.jumlah}"
