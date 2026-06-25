from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework.validators import UniqueValidator
from .models import Barang, Peminjaman, Pengembalian, UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'nip', 'no_telepon', 'alamat', 'jabatan', 'role', 'foto']
        read_only_fields = ['id']

class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined', 'profile']
        read_only_fields = ['id', 'is_staff', 'is_active', 'date_joined']

class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all())]
    )
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )
    password2 = serializers.CharField(write_only=True, required=True)

    nip = serializers.CharField(required=False, allow_blank=True)
    no_telepon = serializers.CharField(required=False, allow_blank=True)
    alamat = serializers.CharField(required=False, allow_blank=True)
    jabatan = serializers.CharField(required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES, required=False, default='UMUM')

    class Meta:
        model = User
        fields = ('username', 'password', 'password2', 'email', 'first_name', 'last_name', 
                 'nip', 'no_telepon', 'alamat', 'jabatan', 'role')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        profile_data = {
            'nip': validated_data.pop('nip', ''),
            'no_telepon': validated_data.pop('no_telepon', ''),
            'alamat': validated_data.pop('alamat', ''),
            'jabatan': validated_data.pop('jabatan', ''),
            'role': validated_data.pop('role', 'UMUM'),
        }
        user = User.objects.create(
            username=validated_data['username'],
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name']
        )
        user.set_password(validated_data['password'])
        user.save()
        profile = user.profile
        for key, value in profile_data.items():
            if value:
                setattr(profile, key, value)
        profile.save()
        
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)

class BarangSerializer(serializers.ModelSerializer):
    created_by_detail = UserSerializer(source='created_by', read_only=True)
    updated_by_detail = UserSerializer(source='updated_by', read_only=True)
    
    class Meta:
        model = Barang
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at', 'created_by', 'updated_by']

class PeminjamanSerializer(serializers.ModelSerializer):
    peminjam_detail = UserSerializer(source='peminjam', read_only=True)
    barang_detail = BarangSerializer(source='barang', read_only=True)
    approved_by_detail = UserSerializer(source='approved_by', read_only=True)
    
    class Meta:
        model = Peminjaman
        fields = '__all__'
        read_only_fields = ['kode_peminjaman', 'created_at', 'updated_at', 'peminjam', 'status', 
                           'approved_by', 'approved_at']

class PeminjamanCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Peminjaman
        fields = ['barang', 'jumlah', 'tanggal_pinjam', 'tanggal_kembali_rencana', 
                 'surat_permohonan', 'keterangan']
    
    def validate(self, data):
        barang = data.get('barang')
        jumlah = data.get('jumlah', 1)
        
        if barang.jumlah_tersedia < jumlah:
            raise serializers.ValidationError({
                'jumlah': f'Stok tidak mencukupi. Tersedia: {barang.jumlah_tersedia}'
            })
        return data

class PengembalianSerializer(serializers.ModelSerializer):
    peminjaman_detail = PeminjamanSerializer(source='peminjaman', read_only=True)
    dikembalikan_oleh_detail = UserSerializer(source='dikembalikan_oleh', read_only=True)
    
    class Meta:
        model = Pengembalian
        fields = '__all__'
        read_only_fields = ['kode_pengembalian', 'created_at', 'updated_at', 'dikembalikan_oleh']