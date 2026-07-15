from django import forms
from django.contrib.auth import authenticate

ROLE_CHOICES = [
    ("Admin", "Admin"),
    ("Manager", "Manager"),
    ("Staff", "Staff"),
]


class LoginForm(forms.Form):
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.Select(attrs={"class": "form-select"}))
    username = forms.CharField(
        label="Login ID",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Login ID"}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Password"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        username = cleaned_data.get("username")
        password = cleaned_data.get("password")

        if not username or not password:
            return cleaned_data

        user = authenticate(username=username, password=password)

        if user is None:
            raise forms.ValidationError("Invalid Login ID or Password.")

        if not user.groups.filter(name=role).exists():
            raise forms.ValidationError(
                f"This account is not registered as '{role}'. Select the correct user type."
            )

        cleaned_data["user"] = user
        return cleaned_data
    