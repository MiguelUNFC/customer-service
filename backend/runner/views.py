import os, sys, subprocess
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

# Point this to your script. You can also override with env RUNNER_SCRIPT_PATH.
DEFAULT_SCRIPT = os.path.normpath(os.path.join(settings.BASE_DIR, "..", "automation", "final.py"))
SCRIPT_PATH = os.getenv("RUNNER_SCRIPT_PATH", DEFAULT_SCRIPT)

# New console window on Windows so you SEE Chrome + script output
CREATE_NEW_CONSOLE = 0x00000010

@csrf_exempt
def run_automation(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)

    if not os.path.exists(SCRIPT_PATH):
        return JsonResponse({"detail": f"Script not found at {SCRIPT_PATH}"}, status=404)

    try:
        # run unbuffered (-u) so prints flush; cwd so relative paths work
        cmd = [sys.executable, "-u", SCRIPT_PATH]
        subprocess.Popen(
            cmd,
            cwd=os.path.dirname(SCRIPT_PATH),
            creationflags=CREATE_NEW_CONSOLE,  # visible console window on Windows
        )
        return JsonResponse({"detail": "Automation started."})
    except Exception as e:
        return JsonResponse({"detail": f"Failed to start: {e}"}, status=500)
