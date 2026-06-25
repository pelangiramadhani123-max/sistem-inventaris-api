from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('ADMIN', 'Administrator'),
        ('PEGAWAI', 'Pegawai'),
        ('MAHASISWA', 'Mahasiswa'),
        ('UMUM', 'Umum'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    nip = models.CharField(max_length=50, unique=True, null=True, blank=True, verbose_name="NIP/NIK")
    no_telepon = models.CharField(max_length=20, null=True, blank=True, verbose_name="No Telepon")
    alamat = models.TextField(null=True, blank=True, verbose_name="Alamat")
    jabatan = models.CharField(max_length=100, null=True, blank=True, verbose_name="Jabatan")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='UMUM', verbose_name="Role")
    foto = models.ImageField(upload_to='profile/', null=True, blank=True, verbose_name="Foto")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_profile'
        verbose_name = "Profile User"
        verbose_name_plural = "Profile Users"
    
    def __str__(self):
        return f"Profile {self.user.username}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

class Barang(models.Model):
    KATEGORI_CHOICES = [
        ('ELEKTRONIK', 'Elektronik'),
        ('FURNITUR', 'Furnitur'),
        ('KENDARAAN', 'Kendaraan'),
        ('PERALATAN', 'Peralatan'),
        ('LAINNYA', 'Lainnya'),
    ]
    
    STATUS_CHOICES = [
        ('TERSEDIA', 'Tersedia'),
        ('DIPINJAM', 'Dipinjam'),
        ('RUSAK', 'Rusak'),
        ('PERBAIKAN', 'Dalam Perbaikan'),
    ]
    
    kode_barang = models.CharField(max_length=50, unique=True, verbose_name="Kode Barang")
    nama_barang = models.CharField(max_length=200, verbose_name="Nama Barang")
    kategori = models.CharField(max_length=20, choices=KATEGORI_CHOICES, verbose_name="Kategori")
    deskripsi = models.TextField(blank=True, verbose_name="Deskripsi")
    jumlah_total = models.IntegerField(default=1, verbose_name="Jumlah Total")
    jumlah_tersedia = models.IntegerField(default=1, verbose_name="Jumlah Tersedia")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='TERSEDIA', verbose_name="Status")
    lokasi = models.CharField(max_length=100, blank=True, verbose_name="Lokasi")
    gambar = models.ImageField(upload_to='barang/', null=True, blank=True, verbose_name="Gambar")
    created_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='barang_dibuat',
        verbose_name="Dibuat Oleh"
    )
    updated_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='barang_diupdate',
        verbose_name="Diupdate Oleh"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Dibuat Pada")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Diupdate Pada")
    
    class Meta:
        db_table = 'barang'
        ordering = ['-created_at']
        verbose_name = "Barang"
        verbose_name_plural = "Barang-barang"
    
    def __str__(self):
        return f"{self.kode_barang} - {self.nama_barang}"


class Peminjaman(models.Model):
    STATUS_CHOICES = [
        ('MENUNGGU', 'Menunggu Persetujuan'),
        ('DISETUJUI', 'Disetujui'),
        ('DIPINJAM', 'Sedang Dipinjam'),
        ('DIKEMBALIKAN', 'Dikembalikan'),
        ('DITOLAK', 'Ditolak'),
        ('TERLAMBAT', 'Terlambat'),
    ]
    kode_peminjaman = models.CharField(max_length=50, unique=True, verbose_name="Kode Peminjaman")
    barang = models.ForeignKey(Barang, on_delete=models.CASCADE, related_name='peminjaman', verbose_name="Barang")
    peminjam = models.ForeignKey(User, on_delete=models.CASCADE, related_name='peminjaman', verbose_name="Peminjam")
    jumlah = models.IntegerField(default=1, verbose_name="Jumlah")
    tanggal_pinjam = models.DateTimeField(default=timezone.now, verbose_name="Tanggal Pinjam")
    tanggal_kembali_rencana = models.DateTimeField(verbose_name="Tanggal Kembali Rencana")
    tanggal_kembali_aktual = models.DateTimeField(null=True, blank=True, verbose_name="Tanggal Kembali Aktual")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='MENUNGGU', verbose_name="Status")
    surat_permohonan = models.FileField(
        upload_to='surat_peminjaman/', 
        null=True, 
        blank=True,
        verbose_name="Surat Permohonan"
    )
    keterangan = models.TextField(blank=True, verbose_name="Keterangan")
    approved_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='peminjaman_disetujui',
        verbose_name="Disetujui Oleh"
    )
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name="Disetujui Pada")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Dibuat Pada")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Diupdate Pada")
    
    class Meta:
        db_table = 'peminjaman'
        ordering = ['-created_at']
        verbose_name = "Peminjaman"
        verbose_name_plural = "Peminjaman-peminjaman"
    
    def __str__(self):
        return f"{self.kode_peminjaman} - {self.peminjam.username}"


class Pengembalian(models.Model):
    KONDISI_CHOICES = [
        ('BAIK', 'Baik'),
        ('RUSAK_RINGAN', 'Rusak Ringan'),
        ('RUSAK_BERAT', 'Rusak Berat'),
        ('HILANG', 'Hilang'),
    ]
    peminjaman = models.OneToOneField(
        Peminjaman, 
        on_delete=models.CASCADE, 
        related_name='pengembalian',
        verbose_name="Peminjaman"
    )
    kode_pengembalian = models.CharField(max_length=50, unique=True, verbose_name="Kode Pengembalian")
    tanggal_kembali = models.DateTimeField(default=timezone.now, verbose_name="Tanggal Kembali")
    kondisi_barang = models.CharField(max_length=20, choices=KONDISI_CHOICES, default='BAIK', verbose_name="Kondisi Barang")
    denda = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Denda")
    catatan = models.TextField(blank=True, verbose_name="Catatan")
    dikembalikan_oleh = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='pengembalian_dilakukan',
        verbose_name="Dikembalikan Oleh"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Dibuat Pada")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Diupdate Pada")
    
    class Meta:
        db_table = 'pengembalian'
        ordering = ['-created_at']
        verbose_name = "Pengembalian"
        verbose_name_plural = "Pengembalian-pengembalian"
    
    def __str__(self):
        return f"{self.kode_pengembalian} - {self.peminjaman.peminjam.username}"