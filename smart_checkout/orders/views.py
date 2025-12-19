from django.shortcuts import render, redirect , get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum
from django.db.models.functions import TruncDate
from decimal import Decimal
from .models import Order, OrderItem
from products.models import Product
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import json, hashlib
from django.conf import settings

def checkout(request):
    cart = request.session.get("cart", {})

    if not cart:
        return redirect("cart_view")

    # Get store from first product
    first_key = next(iter(cart))
    product = Product.objects.get(qr_token=first_key)
    store = product.store

    total_amount = sum(Decimal(item["total"]) for item in cart.values())

    order = Order.objects.create(
        store=store,
        total_amount=total_amount,
        is_paid=True   # for now (payment step later)
    )

    for key, item in cart.items():
        product = Product.objects.get(qr_token=key)

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=item["qty"],
            price=item["price"]
        )

        # reduce stock
        product.stock -= item["qty"]
        product.save()

    # clear cart
    request.session["cart"] = {}
    request.session.modified = True

    return redirect("payment", order_id=order.id)

def payment(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        method = request.POST.get("payment_method")

        order.payment_method = method
        order.is_paid = True
        order.save()

        return redirect("invoice", order_id=order.id)

    return render(request, "orders/payment.html", {"order": order})

def invoice_pdf(request, order_id):
    order = Order.objects.get(id=order_id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.id}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    y = height - 50
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, y, "Smart Checkout - Invoice")

    y -= 40
    p.setFont("Helvetica", 11)
    p.drawString(50, y, f"Order ID: {order.id}")
    y -= 20
    p.drawString(50, y, f"Date: {order.created_at.strftime('%d-%m-%Y %H:%M')}")
    y -= 20
    p.drawString(50, y, f"Payment Method: {order.payment_method}")
    y -= 30

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Items")
    y -= 20

    p.setFont("Helvetica", 11)
    for item in order.items.all():
        line = f"{item.product.name}  x  {item.quantity}  =  ₹{item.price * item.quantity}"
        p.drawString(50, y, line)
        y -= 18

    y -= 20
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, f"Grand Total: ₹{order.total_amount}")

    y -= 30
    p.setFont("Helvetica", 10)
    p.drawString(50, y, "Thank you for shopping with us!")

    p.showPage()
    p.save()

    return response

def generate_verification_data(order):
    payload = {
        "order_id": order.id,
        "amount": float(order.total_amount),
    }

    raw = json.dumps(payload) + settings.SECRET_KEY
    payload["hash"] = hashlib.sha256(raw.encode()).hexdigest()

    return json.dumps(payload)


def invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    verification_data = generate_verification_data(order)

    return render(request, "orders/invoice.html", {
        "order": order,
        "verification_data": verification_data
    })

def admin_dashboard(request):
    orders = Order.objects.all().order_by("-created_at")

    total_sales = sum(order.total_amount for order in orders if order.is_paid)
    total_orders = orders.count()
   
    sales_by_date_qs = (
        Order.objects.filter(is_paid=True)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(total=Sum("total_amount"))
        .order_by("day")
    )

    sales_labels = [str(row["day"]) for row in sales_by_date_qs]
    sales_values = [float(row["total"]) for row in sales_by_date_qs]

    payment_qs = (
        Order.objects.filter(is_paid=True)
        .values("payment_method")
        .annotate(count=Sum(1))
    )
    payment_labels = [row["payment_method"] or "Unknown" for row in payment_qs]
    payment_values = [row["count"] for row in payment_qs]
    return render(request, "orders/admin_dashboard.html", {
        "orders": orders,
        "total_sales": total_sales,
        "total_orders": total_orders,
        "sales_labels": sales_labels,
        "sales_values": sales_values,
        "payment_labels": payment_labels,
        "payment_values": payment_values,
    })
