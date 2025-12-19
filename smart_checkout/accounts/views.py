from django.http import HttpResponse
from django.shortcuts import render
def home(request):
    return HttpResponse("Smart Checkout System is running 🚀")

def scan_page(request):
    return render(request, 'scan.html')