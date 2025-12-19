from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Product
from .services import generate_product_qr


@receiver(post_save, sender=Product)
def create_qr_for_product(sender, instance, created, **kwargs):
    if created and not instance.qr_image:
        generate_product_qr(instance)
