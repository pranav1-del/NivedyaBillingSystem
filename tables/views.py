from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from billing.models import CartItem
from .models import RestaurantTable


@role_required("Admin", "Manager")
def table_list(request):
    tables = RestaurantTable.objects.all()
    occupied_ids = set(
        CartItem.objects.filter(table__isnull=False)
        .values_list("table_id", flat=True)
        .distinct()
    )

    context = {
        "tables": tables,
        "occupied_ids": occupied_ids,
    }
    return render(request, "tables/table_list.html", context)


@role_required("Admin")
def table_add(request):
    if request.method == "POST":
        table_number = request.POST.get("table_number")
        capacity = request.POST.get("capacity") or 4
        if table_number:
            RestaurantTable.objects.get_or_create(
                table_number=table_number,
                defaults={"capacity": capacity},
            )
    return redirect("table_list")


@role_required("Admin")
def table_delete(request, table_id):
    table = get_object_or_404(RestaurantTable, id=table_id)

    if request.method == "POST":
        if CartItem.objects.filter(table=table).exists():
            messages.error(
                request,
                f"Table {table.table_number} has an active order. "
                "Generate or clear its bill before deleting the table.",
            )
            return redirect("table_list")

        table.delete()
        messages.success(request, f"Table {table.table_number} deleted.")

    return redirect("table_list")