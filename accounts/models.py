from django.db import models

# accounts uses Django's built-in User + Group models for Admin/Manager/Staff
# roles — no custom models needed here. See accounts/forms.py for the
# role-validated login form and accounts/decorators.py for role_required().