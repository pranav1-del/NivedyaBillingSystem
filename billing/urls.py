from django.urls import path
from . import views

urlpatterns = [
    path("", views.pos, name="pos"),

    path("table/<int:table_id>/", views.select_table, name="select_table"),
    path("takeaway/", views.select_takeaway, name="select_takeaway"),

    path("add/<int:item_id>/", views.add_to_cart, name="add_to_cart"),
    path("increase/<int:cart_id>/", views.increase_quantity, name="increase_quantity"),
    path("decrease/<int:cart_id>/", views.decrease_quantity, name="decrease_quantity"),
    path("remove/<int:cart_id>/", views.remove_item, name="remove_item"),

    path("generate/", views.generate_bill, name="generate_bill"),
    path("pending/", views.pending_bills, name="pending_bills"),
    path("bill/<int:bill_id>/", views.bill_detail, name="bill_detail"),
    path("bill/<int:bill_id>/settle/", views.settle_bill, name="settle_bill"),
    path("bill/<int:bill_id>/print/", views.bill_print, name="bill_print"),
]