from django.urls import path
from .views import (
    run_automation,
    run_monday,
    run_capreit,
    booking_payments,
    booking_payments_csv,
    calc_moveout,
    email_moveout_quote,
)

urlpatterns = [
    path("run-automation/", run_automation),
    path("run-monday/", run_monday),
    path("run-capreit/", run_capreit),
    path("booking-payments/", booking_payments),
    path("booking-payments/csv", booking_payments_csv),
    path("calc-moveout/", calc_moveout),
    path("email-moveout-quote/", email_moveout_quote),
]
