from django.urls import path
from . import views

urlpatterns = [
    path("", views.table_list, name="table_list"),
    path("add/", views.table_add, name="table_add"),
    path("delete/<int:table_id>/", views.table_delete, name="table_delete"),
]