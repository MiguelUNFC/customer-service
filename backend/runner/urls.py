from django.urls import path
from .views import run_automation

urlpatterns = [
    path("run-automation/", run_automation),
]
