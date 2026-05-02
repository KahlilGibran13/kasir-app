from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Admin
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/menu/', views.kelola_menu, name='kelola_menu'),
    path('admin-panel/menu/tambah/', views.tambah_menu, name='tambah_menu'),
    path('admin-panel/menu/edit/<int:pk>/', views.edit_menu, name='edit_menu'),
    path('admin-panel/menu/hapus/<int:pk>/', views.hapus_menu, name='hapus_menu'),
    path('admin-panel/laporan/', views.laporan_transaksi, name='laporan_transaksi'),
    # INI YANG TADI KURANG:
    path('admin-panel/laporan/hapus/<int:pk>/', views.hapus_transaksi, name='hapus_transaksi'),

    # Kasir
    path('kasir/', views.kasir_pos, name='kasir_pos'),
    path('kasir/simpan/', views.simpan_transaksi, name='simpan_transaksi'),
    path('kasir/struk/<int:pk>/', views.struk_transaksi, name='struk_transaksi'),
]