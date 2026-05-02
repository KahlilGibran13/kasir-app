from django.contrib import admin
from .models import Menu, Kategori, Transaksi, ItemTransaksi

admin.site.register(Menu)
admin.site.register(Kategori)

class ItemInline(admin.TabularInline):
    model = ItemTransaksi
    extra = 0

@admin.register(Transaksi)
class TransaksiAdmin(admin.ModelAdmin):
    inlines = [ItemInline]
    list_display = ['nomor_transaksi', 'kasir', 'total', 'status', 'tanggal']
