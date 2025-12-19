import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Product


@csrf_exempt
def scan_qr(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    try:
        data = json.loads(request.body)

        product_id = data.get('product_id')
        store_id = data.get('store_id')
        token = data.get('token')

        product = Product.objects.get(
            id=product_id,
            store_id=store_id,
            qr_token=token,
            is_active=True
        )

        if product.stock <= 0:
            return JsonResponse({'error': 'Out of stock'}, status=400)

        return JsonResponse({
            'success': True,
            'product': {
                'id': product.id,
                'name': product.name,
                'price': str(product.price),
                'store': product.store.name
            }
        })

    except Product.DoesNotExist:
        return JsonResponse({'error': 'Invalid QR'}, status=400)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
