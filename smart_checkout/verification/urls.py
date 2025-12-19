from django.urls import path
from .views import verify_exit

urlpatterns = [
    path("verify/", verify_exit, name="verify_exit"),
]
