from django.urls import path
from accounts import views

urlpatterns = [
    path('', views.home, name='home'),
    path('scan/', views.scan_page, name='scan_page'),

]
