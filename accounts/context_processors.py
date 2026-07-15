from django.conf import settings


def restaurant_settings(request):
    """
    Injects restaurant_name and restaurant_logo into every template.
    Falls back to settings.RESTAURANT_NAME if the settings_app table
    hasn't been migrated yet (e.g. first run, before `migrate`).
    """
    try:
        from settings_app.models import RestaurantSettings
        obj = RestaurantSettings.load()
        return {
            "restaurant_name": obj.restaurant_name,
            "restaurant_logo": obj.logo,
        }
    except Exception:
        return {
            "restaurant_name": settings.RESTAURANT_NAME,
            "restaurant_logo": None,
        }