from django.contrib import messages
from django.shortcuts import render, redirect

from accounts.decorators import role_required
from .models import RestaurantSettings
from .forms import RestaurantSettingsForm


@role_required("Admin")
def settings_view(request):
    settings_obj = RestaurantSettings.load()

    if request.method == "POST":
        form = RestaurantSettingsForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Settings updated.")
            return redirect("settings_view")
    else:
        form = RestaurantSettingsForm(instance=settings_obj)

    return render(request, "settings_app/settings.html", {"form": form})