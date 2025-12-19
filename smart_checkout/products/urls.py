from django.urls import path
from .views import scan_qr

urlpatterns = [
    path('scan/', scan_qr, name='scan_qr'),
]
