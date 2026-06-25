from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.utils import timezone  # ← TAMBAHKAN INI
from .models import Barang, Peminjaman, Pengembalian
from .serializers import *

# ============ AUTH ============
class LoginView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        user = authenticate(username=request.data.get('username'), password=request.data.get('password'))
        if not user:
            return Response({'error': 'Username atau password salah'}, status=400)
        
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        })

class RegisterView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        user = User.objects.create_user(
            username=request.data['username'],
            password=request.data['password'],
            email=request.data.get('email', '')
        )
        token = Token.objects.create(user=user)
        return Response({
            'token': token.key,
            'user': {'id': user.id, 'username': user.username}
        }, status=201)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        request.user.auth_token.delete()
        return Response({'message': 'Logout berhasil'})

# ============ CRUD BARANG ============
class BarangListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        barang = Barang.objects.all()
        serializer = BarangSerializer(barang, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = BarangSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class BarangDetailView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        barang = get_object_or_404(Barang, pk=pk)
        serializer = BarangSerializer(barang)
        return Response(serializer.data)
    
    def put(self, request, pk):
        barang = get_object_or_404(Barang, pk=pk)
        serializer = BarangSerializer(barang, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    
    def patch(self, request, pk):
        barang = get_object_or_404(Barang, pk=pk)
        serializer = BarangSerializer(barang, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    
    def delete(self, request, pk):
        barang = get_object_or_404(Barang, pk=pk)
        barang.delete()
        return Response({'message': 'Barang deleted'}, status=204)

# ============ CRUD PEMINJAMAN ============
class PeminjamanListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        if request.user.is_staff:
            peminjaman = Peminjaman.objects.all()
        else:
            peminjaman = Peminjaman.objects.filter(peminjam=request.user)
        serializer = PeminjamanSerializer(peminjaman, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = PeminjamanCreateSerializer(data=request.data)
        if serializer.is_valid():
            barang = serializer.validated_data['barang']
            jumlah = serializer.validated_data['jumlah']
            
            if barang.jumlah_tersedia < jumlah:
                return Response({
                    'error': f'Stok tidak cukup. Tersedia: {barang.jumlah_tersedia}'
                }, status=400)
            
            barang.jumlah_tersedia -= jumlah
            if barang.jumlah_tersedia == 0:
                barang.status = 'DIPINJAM'
            barang.save()
            
            peminjaman = serializer.save(
                peminjam=request.user,
                kode_peminjaman=f"PJM{timezone.now().strftime('%Y%m%d%H%M%S')}{request.user.id}"
            )
            return Response(PeminjamanSerializer(peminjaman).data, status=201)
        return Response(serializer.errors, status=400)

class PeminjamanDetailView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        if request.user.is_staff:
            peminjaman = get_object_or_404(Peminjaman, pk=pk)
        else:
            peminjaman = get_object_or_404(Peminjaman, pk=pk, peminjam=request.user)
        serializer = PeminjamanSerializer(peminjaman)
        return Response(serializer.data)
    
    def put(self, request, pk):
        peminjaman = get_object_or_404(Peminjaman, pk=pk)
        serializer = PeminjamanSerializer(peminjaman, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    
    def patch(self, request, pk):
        peminjaman = get_object_or_404(Peminjaman, pk=pk)
        serializer = PeminjamanSerializer(peminjaman, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    
    def delete(self, request, pk):
        peminjaman = get_object_or_404(Peminjaman, pk=pk)
        
        barang = peminjaman.barang
        barang.jumlah_tersedia += peminjaman.jumlah
        if barang.jumlah_tersedia > 0:
            barang.status = 'TERSEDIA'
        barang.save()
        
        peminjaman.delete()
        return Response({'message': 'Peminjaman deleted'}, status=204)

class PeminjamanApproveView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        peminjaman = get_object_or_404(Peminjaman, pk=pk)
        
        if peminjaman.status != 'MENUNGGU':
            return Response({
                'error': 'Peminjaman sudah diproses'
            }, status=400)
        
        peminjaman.status = 'APPROVED'
        peminjaman.approved_by = request.user
        peminjaman.approved_at = timezone.now()
        peminjaman.save()
        return Response(PeminjamanSerializer(peminjaman).data)

class PeminjamanRejectView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        peminjaman = get_object_or_404(Peminjaman, pk=pk)
        
        if peminjaman.status != 'MENUNGGU':
            return Response({
                'error': 'Peminjaman sudah diproses'
            }, status=400)
        
        barang = peminjaman.barang
        barang.jumlah_tersedia += peminjaman.jumlah
        if barang.jumlah_tersedia > 0:
            barang.status = 'TERSEDIA'
        barang.save()
        
        peminjaman.status = 'REJECTED'
        peminjaman.approved_by = request.user
        peminjaman.approved_at = timezone.now()
        peminjaman.save()
        return Response(PeminjamanSerializer(peminjaman).data)

# ============ CRUD PENGEMBALIAN ============
class PengembalianListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        if request.user.is_staff:
            pengembalian = Pengembalian.objects.all()
        else:
            pengembalian = Pengembalian.objects.filter(peminjaman__peminjam=request.user)
        serializer = PengembalianSerializer(pengembalian, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = PengembalianSerializer(data=request.data)
        if serializer.is_valid():
            peminjaman = serializer.validated_data['peminjaman']
            
            if hasattr(peminjaman, 'pengembalian'):
                return Response({
                    'error': 'Peminjaman sudah dikembalikan'
                }, status=400)
            
            if peminjaman.status != 'APPROVED':
                return Response({
                    'error': f'Peminjaman status: {peminjaman.status}, harus APPROVED'
                }, status=400)
            
            now = timezone.now()
            
            barang = peminjaman.barang
            barang.jumlah_tersedia += peminjaman.jumlah
            if barang.jumlah_tersedia > 0:
                barang.status = 'TERSEDIA'
            barang.save()
            
            denda = 0
            if peminjaman.tanggal_kembali_rencana < now:
                selisih_hari = (now - peminjaman.tanggal_kembali_rencana).days
                denda = selisih_hari * 10000
            
            kode = f"KMB{timezone.now().strftime('%Y%m%d%H%M%S')}{request.user.id}"
            
            peminjaman.status = 'RETURNED'
            peminjaman.tanggal_kembali_aktual = now
            peminjaman.save()
            
            pengembalian = serializer.save(
                kode_pengembalian=kode,
                tanggal_kembali=now,
                denda=denda,
                dikembalikan_oleh=request.user
            )
            
            return Response({
                'status': 'success',
                'message': 'Pengembalian berhasil dicatat',
                'data': PengembalianSerializer(pengembalian).data
            }, status=201)
        return Response(serializer.errors, status=400)

class PengembalianDetailView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        if request.user.is_staff:
            pengembalian = get_object_or_404(Pengembalian, pk=pk)
        else:
            pengembalian = get_object_or_404(Pengembalian, pk=pk, peminjaman__peminjam=request.user)
        serializer = PengembalianSerializer(pengembalian)
        return Response(serializer.data)
    
    def put(self, request, pk):
        pengembalian = get_object_or_404(Pengembalian, pk=pk)
        serializer = PengembalianSerializer(pengembalian, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    
    def patch(self, request, pk):
        pengembalian = get_object_or_404(Pengembalian, pk=pk)
        serializer = PengembalianSerializer(pengembalian, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    
    def delete(self, request, pk):
        pengembalian = get_object_or_404(Pengembalian, pk=pk)
        
        peminjaman = pengembalian.peminjaman
        peminjaman.status = 'APPROVED'
        peminjaman.tanggal_kembali_aktual = None
        peminjaman.save()
        
        barang = peminjaman.barang
        barang.jumlah_tersedia -= peminjaman.jumlah
        if barang.jumlah_tersedia == 0:
            barang.status = 'DIPINJAM'
        barang.save()
        
        pengembalian.delete()
        return Response({'message': 'Pengembalian deleted'}, status=204)