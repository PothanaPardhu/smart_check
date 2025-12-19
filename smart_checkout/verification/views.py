import json, hashlib
from django.http import JsonResponse
from orders.models import Order
from django.conf import settings


def verify_exit(request):
    if request.method == "POST":
        data = json.loads(request.body)

        order_id = data.get("order_id")
        hash_val = data.get("hash")

        try:
            order = Order.objects.get(id=order_id, is_paid=True)
        except Order.DoesNotExist:
            return JsonResponse({"status": "invalid"})

        if order.is_verified:
            return JsonResponse({"status": "already_used"})

        raw = json.dumps({
            "order_id": order.id,
            "amount": float(order.total_amount)
        }) + settings.SECRET_KEY

        if hashlib.sha256(raw.encode()).hexdigest() != hash_val:
            return JsonResponse({"status": "tampered"})

        order.is_verified = True
        order.save()

        return JsonResponse({"status": "verified"})
