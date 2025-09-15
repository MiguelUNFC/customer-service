import os, sys, subprocess, json
from django.http import JsonResponse, FileResponse, HttpResponseBadRequest, HttpResponseNotFound
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

# ---------------- Existing fire-and-forget runners ----------------

# final.py
DEFAULT_SCRIPT = os.path.normpath(os.path.join(settings.BASE_DIR, "..", "automation", "final.py"))
SCRIPT_PATH = os.getenv("RUNNER_SCRIPT_PATH", DEFAULT_SCRIPT)

# monday.py
DEFAULT_MONDAY_SCRIPT = os.path.normpath(os.path.join(settings.BASE_DIR, "..", "automation", "monday.py"))
MONDAY_SCRIPT_PATH = os.getenv("RUNNER_MONDAY_SCRIPT_PATH", DEFAULT_MONDAY_SCRIPT)

# OPTIONAL: booking.py as fire-and-forget (same style as above) — only if you want it
DEFAULT_BOOKING_SCRIPT = os.path.normpath(os.path.join(settings.BASE_DIR, "..", "automation", "booking.py"))
BOOKING_SCRIPT_PATH = os.getenv("RUNNER_BOOKING_SCRIPT_PATH", DEFAULT_BOOKING_SCRIPT)

# New console window on Windows so you SEE Chrome + script output
CREATE_NEW_CONSOLE = 0x00000010


@csrf_exempt
def run_automation(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    if not os.path.exists(SCRIPT_PATH):
        return JsonResponse({"detail": f"Script not found at {SCRIPT_PATH}"}, status=404)
    try:
        cmd = [sys.executable, "-u", SCRIPT_PATH]
        subprocess.Popen(cmd, cwd=os.path.dirname(SCRIPT_PATH), creationflags=CREATE_NEW_CONSOLE)
        return JsonResponse({"detail": "Automation started."})
    except Exception as e:
        return JsonResponse({"detail": f"Failed to start: {e}"}, status=500)


@csrf_exempt
def run_monday(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    if not os.path.exists(MONDAY_SCRIPT_PATH):
        return JsonResponse({"detail": f"Script not found at {MONDAY_SCRIPT_PATH}"}, status=404)
    try:
        cmd = [sys.executable, "-u", MONDAY_SCRIPT_PATH]
        subprocess.Popen(cmd, cwd=os.path.dirname(MONDAY_SCRIPT_PATH), creationflags=CREATE_NEW_CONSOLE)
        return JsonResponse({"detail": "Monday automation started."})
    except Exception as e:
        return JsonResponse({"detail": f"Failed to start: {e}"}, status=500)


# OPTIONAL: fire-and-forget booking runner (keeps the “same format”)
@csrf_exempt
def run_booking(request):
    """
    POST {"booking_id": "..."} -> spawn automation/booking.py --booking-id <id>
    Only needed if you want the identical pattern as run_automation/run_monday.
    Your React UI doesn't need this if it uses the JSON endpoint below.
    """
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)

    if not os.path.exists(BOOKING_SCRIPT_PATH):
        return JsonResponse({"detail": f"Script not found at {BOOKING_SCRIPT_PATH}"}, status=404)

    try:
        body = json.loads(request.body.decode("utf-8") or "{}")
        booking_id = str(body.get("booking_id", "")).strip()
        if not booking_id:
            return HttpResponseBadRequest("booking_id is required")

        cmd = [sys.executable, "-u", BOOKING_SCRIPT_PATH, "--booking-id", booking_id]
        subprocess.Popen(cmd, cwd=os.path.dirname(BOOKING_SCRIPT_PATH), creationflags=CREATE_NEW_CONSOLE)
        return JsonResponse({"detail": "Booking automation started."})
    except Exception as e:
        return JsonResponse({"detail": f"Failed to start: {e}"}, status=500)


# ---------------- JSON + CSV endpoints (React uses these) ----------------

# Make the /automation folder importable so we can `from booking import ...`
AUTOMATION_DIR = os.path.normpath(os.path.join(settings.BASE_DIR, "..", "automation"))
if AUTOMATION_DIR not in sys.path:
    sys.path.append(AUTOMATION_DIR)

# booking.py in /automation must expose: scrape_booking_payments(booking_id) and OUTPUT_DIR
from booking import scrape_booking_payments, OUTPUT_DIR  # noqa: E402


@csrf_exempt
def booking_payments(request):
    """POST {"booking_id": "..."} -> run Selenium in-process, save CSV, return rows/totals JSON."""
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
        booking_id = str(payload.get("booking_id", "")).strip()
        if not booking_id:
            return HttpResponseBadRequest("booking_id is required")

        data = scrape_booking_payments(booking_id)  # prints to Django terminal too
        return JsonResponse({
            "booking_id": data["booking_id"],
            "rows": data["rows"],
            "totals": data["totals"],
        })
    except Exception as e:
        return JsonResponse({"detail": str(e)}, status=500)


def booking_payments_csv(request):
    """GET ?booking_id=XXXX -> stream the CSV (generates it if missing)."""
    booking_id = str(request.GET.get("booking_id", "")).strip()
    if not booking_id:
        return HttpResponseBadRequest("booking_id is required")

    path = os.path.join(OUTPUT_DIR, f"{booking_id}_table.csv")
    if not os.path.exists(path):
        try:
            scrape_booking_payments(booking_id)
        except Exception as e:
            return JsonResponse({"detail": str(e)}, status=500)
    if not os.path.exists(path):
        return HttpResponseNotFound("CSV not found")

    return FileResponse(open(path, "rb"), as_attachment=True, filename=f"{booking_id}_table.csv")

# make /automation importable
AUTOMATION_DIR = os.path.normpath(os.path.join(settings.BASE_DIR, "..", "automation"))
if AUTOMATION_DIR not in sys.path:
    sys.path.append(AUTOMATION_DIR)

from calculator import compute_moveout_quote, email_moveout_quote as send_moveout_email

@csrf_exempt
def calc_moveout(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
        booking_id = str(payload.get("booking_id", "")).strip()
        move_out_iso = str(payload.get("move_out_date", "")).strip()
        if not booking_id or not move_out_iso:
            return HttpResponseBadRequest("booking_id and move_out_date are required (YYYY-MM-DD).")
        data = compute_moveout_quote(booking_id, move_out_iso)
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({"detail": str(e)}, status=500)


@csrf_exempt
def email_moveout_quote(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
        email = str(payload.get("email", "")).strip()
        booking_id = str(payload.get("booking_id", "")).strip()
        move_out_iso = str(payload.get("move_out_date", "")).strip()
        if not (email and booking_id and move_out_iso):
            return HttpResponseBadRequest("email, booking_id, move_out_date are required.")
        send_moveout_email(email, booking_id, move_out_iso)
        return JsonResponse({"detail": "Email sent."})
    except Exception as e:
        return JsonResponse({"detail": str(e)}, status=500)
    
    # --- add near your other script paths ---
DEFAULT_CAPREIT_SCRIPT = os.path.normpath(
    os.path.join(settings.BASE_DIR, "..", "automation", "capreit.py")
)
CAPREIT_SCRIPT_PATH = os.getenv("RUNNER_CAPREIT_SCRIPT_PATH", DEFAULT_CAPREIT_SCRIPT)

@csrf_exempt
def run_capreit(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    if not os.path.exists(CAPREIT_SCRIPT_PATH):
        return JsonResponse({"detail": f"Script not found at {CAPREIT_SCRIPT_PATH}"}, status=404)
    try:
        cmd = [sys.executable, "-u", CAPREIT_SCRIPT_PATH]
        subprocess.Popen(
            cmd,
            cwd=os.path.dirname(CAPREIT_SCRIPT_PATH),
            creationflags=CREATE_NEW_CONSOLE  # so you can see it on Windows
        )
        return JsonResponse({"detail": "CAPREIT automation started."})
    except Exception as e:
        return JsonResponse({"detail": f"Failed to start: {e}"}, status=500)

