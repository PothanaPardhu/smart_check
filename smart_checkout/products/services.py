import qrcode
from io import BytesIO
from django.core.files import File
import json


def generate_product_qr(product):
    """
    Generates QR code for a product and saves it to qr_image field
    """

    qr_data = {
        "store_id": product.store.id,
        "product_id": product.id,
        "token": str(product.qr_token)
    }

    qr = qrcode.make(json.dumps(qr_data))

    buffer = BytesIO()
    qr.save(buffer, format='PNG')

    filename = f"product_{product.id}_qr.png"
    product.qr_image.save(filename, File(buffer), save=False)

    product.save()
