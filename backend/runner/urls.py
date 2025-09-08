from django.urls import path
from .views import (
    run_automation,
    run_monday,
    booking_payments,
    booking_payments_csv,
    calc_moveout,                 # NEW
    email_moveout_quote,          # NEW
)

urlpatterns = [
    path("run-automation/", run_automation),
    path("run-monday/", run_monday),
    path("booking-payments/", booking_payments),
    path("booking-payments/csv", booking_payments_csv),
    path("calc-moveout/", calc_moveout),                   # NEW
    path("email-moveout-quote/", email_moveout_quote),     # NEW
]
