from django.urls import path
from .views import (
    run_automation,
    run_monday,
    run_booking,                 # OPTIONAL (same “run-xxx/” pattern)
    booking_payments,            # JSON for React
    booking_payments_csv,        # CSV download
)

urlpatterns = [
    path("run-automation/", run_automation),
    path("run-monday/", run_monday),
    path("run-booking/", run_booking),                     # OPTIONAL
    path("booking-payments/", booking_payments),      # JSON endpoint
    path("booking-payments/csv", booking_payments_csv),
]
