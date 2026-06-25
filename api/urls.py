from django.urls import path
from .views import *

urlpatterns = [
    # Auth
    path('auth/login/', LoginView.as_view()),
    path('auth/register/', RegisterView.as_view()),
    path('auth/logout/', LogoutView.as_view()),
    
    # CRUD Barang
    path('barang/', BarangListCreateView.as_view()),
    path('barang/<int:pk>/', BarangDetailView.as_view()),
    
    # CRUD Peminjaman
    path('peminjaman/', PeminjamanListCreateView.as_view()),
    path('peminjaman/<int:pk>/', PeminjamanDetailView.as_view()),
    path('peminjaman/<int:pk>/approve/', PeminjamanApproveView.as_view()),
    path('peminjaman/<int:pk>/reject/', PeminjamanRejectView.as_view()),
    
    # CRUD Pengembalian
    path('pengembalian/', PengembalianListCreateView.as_view()),
    path('pengembalian/<int:pk>/', PengembalianDetailView.as_view()),
]