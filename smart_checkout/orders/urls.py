from django.urls import path
from . import views

urlpatterns = [
    path("checkout/", views.checkout, name="checkout"),
    path("payment/<int:order_id>/", views.payment, name="payment"),
    path("invoice/<int:order_id>/", views.invoice, name="invoice"),
    path("invoice-pdf/<int:order_id>/", views.invoice_pdf, name="invoice_pdf"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),

]
