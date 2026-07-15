from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from .models import MenuItem, Category
from .forms import MenuItemForm


@role_required("Admin", "Manager")
def menu_list(request):
    items = MenuItem.objects.all().select_related("category")
    categories = Category.objects.all()

    context = {
        "items": items,
        "categories": categories,
    }
    return render(request, "menu/menu_list.html", context)


@role_required("Admin", "Manager")
def menu_add(request):
    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Menu item added.")
            return redirect("menu_list")
    else:
        form = MenuItemForm()

    return render(request, "menu/menu_form.html", {"form": form, "title": "Add Menu Item"})


@role_required("Admin", "Manager")
def menu_edit(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)

    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Menu item updated.")
            return redirect("menu_list")
    else:
        form = MenuItemForm(instance=item)

    return render(request, "menu/menu_form.html", {"form": form, "title": "Edit Menu Item"})


@role_required("Admin", "Manager")
def menu_delete(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)

    if request.method == "POST":
        item.delete()
        messages.success(request, "Menu item deleted.")
        return redirect("menu_list")

    return render(request, "menu/menu_confirm_delete.html", {"item": item})