from .models import SiteSettings


def site_settings_context(request):
    """
    Exposes site_settings across all templates.
    """
    return {
        "site_settings": SiteSettings.load(),
    }
