from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Count
from django.utils import timezone
from django.views.decorators.http import require_POST
import json
import datetime
import random
import string

from .models import Menu, Kategori, Transaksi, ItemTransaksi


def is_admin(user):
    return user.groups.filter(name='Admin').exists() or user.is_superuser


def is_kasir(user):
    return user.groups.filter(name='Kasir').exists() or user.is_superuser


# ─── AUTH ────────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Username atau password salah.')
    return render(request, 'core/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    if is_admin(request.user):
        return redirect('admin_dashboard')
    return redirect('kasir_pos')


# ─── ADMIN ───────────────────────────────────────────────────────────────────

@login_required
def admin_dashboard(request):
    if not is_admin(request.user):
        return redirect('kasir_pos')

    today = timezone.now().date()
    bulan_ini = timezone.now().replace(day=1).date()

    total_pendapatan = Transaksi.objects.filter(
        status='selesai'
    ).aggregate(total=Sum('total'))['total'] or 0

    pendapatan_hari_ini = Transaksi.objects.filter(
        status='selesai', tanggal__date=today
    ).aggregate(total=Sum('total'))['total'] or 0

    pendapatan_bulan_ini = Transaksi.objects.filter(
        status='selesai', tanggal__date__gte=bulan_ini
    ).aggregate(total=Sum('total'))['total'] or 0

    total_transaksi = Transaksi.objects.filter(status='selesai').count()
    transaksi_hari_ini = Transaksi.objects.filter(status='selesai', tanggal__date=today).count()

    transaksi_terbaru = Transaksi.objects.select_related('kasir').prefetch_related('items')[:10]

    # Chart data 7 hari terakhir
    labels = []
    data_chart = []
    for i in range(6, -1, -1):
        tanggal = today - datetime.timedelta(days=i)
        pendapatan = Transaksi.objects.filter(
            status='selesai', tanggal__date=tanggal
        ).aggregate(total=Sum('total'))['total'] or 0
        labels.append(tanggal.strftime('%d %b'))
        data_chart.append(int(pendapatan))

    # Menu terlaris
    menu_terlaris = ItemTransaksi.objects.values(
        'nama_menu'
    ).annotate(
        total_terjual=Sum('jumlah'),
        total_pendapatan=Sum('subtotal')
    ).order_by('-total_terjual')[:5]

    context = {
        'total_pendapatan': total_pendapatan,
        'pendapatan_hari_ini': pendapatan_hari_ini,
        'pendapatan_bulan_ini': pendapatan_bulan_ini,
        'total_transaksi': total_transaksi,
        'transaksi_hari_ini': transaksi_hari_ini,
        'transaksi_terbaru': transaksi_terbaru,
        'labels': json.dumps(labels),
        'data_chart': json.dumps(data_chart),
        'menu_terlaris': menu_terlaris,
        'total_menu': Menu.objects.count(),
    }
    return render(request, 'core/admin_dashboard.html', context)


@login_required
def kelola_menu(request):
    if not is_admin(request.user):
        return redirect('kasir_pos')
    menus = Menu.objects.select_related('kategori').all()
    kategoris = Kategori.objects.all()
    return render(request, 'core/kelola_menu.html', {'menus': menus, 'kategoris': kategoris})


@login_required
def tambah_menu(request):
    if not is_admin(request.user):
        return redirect('kasir_pos')
    if request.method == 'POST':
        nama = request.POST.get('nama')
        harga = request.POST.get('harga')
        kategori_id = request.POST.get('kategori')
        tersedia = request.POST.get('tersedia') == 'on'
        deskripsi = request.POST.get('deskripsi', '')
        gambar = request.FILES.get('gambar')

        kategori = Kategori.objects.get(id=kategori_id) if kategori_id else None
        Menu.objects.create(
            nama=nama, harga=harga, kategori=kategori,
            tersedia=tersedia, deskripsi=deskripsi, gambar=gambar
        )
        messages.success(request, f'Menu "{nama}" berhasil ditambahkan.')
        return redirect('kelola_menu')

    kategoris = Kategori.objects.all()
    return render(request, 'core/form_menu.html', {'kategoris': kategoris, 'action': 'Tambah'})


@login_required
def edit_menu(request, pk):
    if not is_admin(request.user):
        return redirect('kasir_pos')
    menu = get_object_or_404(Menu, pk=pk)
    if request.method == 'POST':
        menu.nama = request.POST.get('nama')
        menu.harga = request.POST.get('harga')
        kategori_id = request.POST.get('kategori')
        menu.tersedia = request.POST.get('tersedia') == 'on'
        menu.deskripsi = request.POST.get('deskripsi', '')
        if request.FILES.get('gambar'):
            menu.gambar = request.FILES.get('gambar')
        menu.kategori = Kategori.objects.get(id=kategori_id) if kategori_id else None
        menu.save()
        messages.success(request, f'Menu "{menu.nama}" berhasil diperbarui.')
        return redirect('kelola_menu')
    kategoris = Kategori.objects.all()
    return render(request, 'core/form_menu.html', {'menu': menu, 'kategoris': kategoris, 'action': 'Edit'})


@login_required
def hapus_menu(request, pk):
    if not is_admin(request.user):
        return redirect('kasir_pos')
    menu = get_object_or_404(Menu, pk=pk)
    nama = menu.nama
    menu.delete()
    messages.success(request, f'Menu "{nama}" berhasil dihapus.')
    return redirect('kelola_menu')


@login_required
def laporan_transaksi(request):
    if not is_admin(request.user):
        return redirect('kasir_pos')
    transaksis = Transaksi.objects.select_related('kasir').prefetch_related('items').all()
    total = transaksis.filter(status='selesai').aggregate(total=Sum('total'))['total'] or 0
    return render(request, 'core/laporan.html', {'transaksis': transaksis, 'total': total})

@login_required
def hapus_transaksi(request, pk):
    if not is_admin(request.user):
        return redirect('kasir_pos')
    
    transaksi = get_object_or_404(Transaksi, pk=pk)
    nomor = transaksi.nomor_transaksi
    transaksi.delete()
    
    messages.success(request, f'Transaksi {nomor} berhasil dihapus.')
    return redirect('laporan_transaksi')
# ─── KASIR ───────────────────────────────────────────────────────────────────

@login_required
def kasir_pos(request):
    menus = Menu.objects.filter(tersedia=True).select_related('kategori')
    kategoris = Kategori.objects.all()
    return render(request, 'core/kasir_pos.html', {'menus': menus, 'kategoris': kategoris})


@login_required
@require_POST
def simpan_transaksi(request):
    try:
        data = json.loads(request.body)
        items = data.get('items', [])
        bayar = int(data.get('bayar', 0))

        if not items:
            return JsonResponse({'error': 'Keranjang kosong'}, status=400)

        # generate nomor transaksi
        prefix = 'TRX'
        tanggal = timezone.now().strftime('%Y%m%d')
        suffix = ''.join(random.choices(string.digits, k=4))
        nomor = f"{prefix}{tanggal}{suffix}"

        total = sum(int(item['harga']) * int(item['jumlah']) for item in items)
        kembalian = bayar - total

        if kembalian < 0:
            return JsonResponse({'error': 'Uang bayar kurang'}, status=400)

        transaksi = Transaksi.objects.create(
            kasir=request.user,
            nomor_transaksi=nomor,
            total=total,
            bayar=bayar,
            kembalian=kembalian,
            status='selesai',
        )

        for item in items:
            menu = Menu.objects.get(id=item['menu_id'])
            ItemTransaksi.objects.create(
                transaksi=transaksi,
                menu=menu,
                nama_menu=item['nama'],
                harga_satuan=int(item['harga']),
                jumlah=int(item['jumlah']),
                subtotal=int(item['harga']) * int(item['jumlah']),
            )

        return JsonResponse({
            'success': True,
            'nomor_transaksi': nomor,
            'transaksi_id': transaksi.id,
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def struk_transaksi(request, pk):
    transaksi = get_object_or_404(Transaksi, pk=pk)
    return render(request, 'core/struk.html', {'transaksi': transaksi})
