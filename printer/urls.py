from django.urls import path
from . import views

urlpatterns = [
    path("bill/<int:bill_id>/print/", views.print_bill, name="print_bill"),
]