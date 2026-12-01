"""
WSGI config for daa_project.
"""
import os
import sys
from pathlib import Path
from django.core.wsgi import get_wsgi_application

base_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(base_dir / "apps"))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "daa_project.settings")

application = get_wsgi_application()
