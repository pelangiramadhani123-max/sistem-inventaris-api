from django.contrib import admin
from .models import Barang, Peminjaman, Pengembalian

@admin.register(Barang)
class BarangAdmin(admin.ModelAdmin):
    list_display = ['kode_barang', 'nama_barang', 'kategori', 'jumlah_tersedia', 'status']
    list_filter = ['kategori', 'status']
    search_fields = ['kode_barang', 'nama_barang']

@admin.register(Peminjaman)
class PeminjamanAdmin(admin.ModelAdmin):
    list_display = ['kode_peminjaman', 'barang', 'peminjam', 'jumlah', 'status']
    list_filter = ['status']
    search_fields = ['kode_peminjaman', 'peminjam__username']

@admin.register(Pengembalian)
class PengembalianAdmin(admin.ModelAdmin):
    list_display = ['kode_pengembalian', 'peminjaman', 'tanggal_kembali', 'kondisi_barang', 'denda']
    list_filter = ['kondisi_barang']
    search_fields = ['kode_pengembalian']