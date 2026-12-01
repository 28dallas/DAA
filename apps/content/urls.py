from django.urls import path
from . import views

urlpatterns = [
    path("<slug:slug>/", views.programme_detail_view, name="programme_detail"),
]
