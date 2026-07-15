from django import forms
from .models import RestaurantSettings


class RestaurantSettingsForm(forms.ModelForm):
    class Meta:
        model = RestaurantSettings
        fields = ["restaurant_name", "logo", "address", "phone", "gst_percent"]
        widgets = {
            "restaurant_name": forms.TextInput(attrs={"class": "form-control"}),
            "logo": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "address": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "gst_percent": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        }