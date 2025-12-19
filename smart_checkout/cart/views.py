from django.shortcuts import render, redirect
from django.http import JsonResponse
from products.models import Product


def add_to_cart(request):
    if request.method == "POST":
        qr_token = request.POST.get("qr_token")

        try:
            product = Product.objects.get(qr_token=qr_token, is_active=True)
        except Product.DoesNotExist:
            return JsonResponse({"error": "Product not found"}, status=404)

        if product.stock <= 0:
            return JsonResponse({
                "error": f"{product.name} is out of stock"
            })

        cart = request.session.get("cart", {})
        key = str(product.qr_token)

        if key in cart:
            if cart[key]["qty"] >= product.stock:
                return JsonResponse({
                    "error": f"Only {product.stock} units of {product.name} available in stock"
                })
            cart[key]["qty"] += 1
            cart[key]["total"] = cart[key]["qty"] * cart[key]["price"]
        else:
            cart[key] = {
                "name": product.name,
                "price": float(product.price),
                "qty": 1,
                "total": float(product.price),
            }

        request.session["cart"] = cart
        request.session.modified = True

        grand_total = sum(item["total"] for item in cart.values())

        return JsonResponse({
            "cart": cart,
            "grand_total": grand_total
        })


def cart_view(request):
    cart = request.session.get("cart", {})
    grand_total = sum(item["total"] for item in cart.values())

    return render(request, "cart/cart.html", {
        "cart": cart,
        "grand_total": grand_total
    })


def remove_from_cart(request, key):
    cart = request.session.get("cart", {})
    if key in cart:
        del cart[key]
        request.session["cart"] = cart
        request.session.modified = True
    return redirect("cart_view")


def clear_cart(request):
    request.session["cart"] = {}
    request.session.modified = True
    return redirect("cart_view")
