# automation/calculator.py
import os, re, calendar
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, List

# Reuse the scraper
from booking import scrape_booking_payments  # automation/booking.py

MONEY_Q = Decimal("0.01")

# --- helpers -----------------------------------------------------------------
def _parse_money(s: str) -> Decimal:
    digits = re.sub(r"[^0-9.\-]", "", s or "")
    return Decimal(digits) if digits else Decimal("0")

def _currency_prefix(rows: List[Dict[str, str]]) -> str:
    for r in rows:
        a = r.get("amount", "")
        m = re.search(r"[A-Za-z]*\$\s*", a)
        if m:
            return m.group(0).strip()
        if "C$" in a:
            return "C$"
    return "$"

def _find_base_monthly_rent(rows: List[Dict[str, str]]) -> Decimal:
    # Prefer last non-zero row with "rent" in the title; else last non-zero amount.
    for r in reversed(rows):
        amt = _parse_money(r.get("amount", ""))
        if amt > 0 and "rent" in (r.get("title", "").lower()):
            return amt
    for r in reversed(rows):
        amt = _parse_money(r.get("amount", ""))
        if amt > 0:
            return amt
    raise ValueError("No non-zero monthly amount found in payments table.")

# --- main API ----------------------------------------------------------------
def compute_moveout_quote(booking_id: str, move_out_date_iso: str) -> Dict[str, Any]:
    """
    Returns a dict with:
    - booking_id, move_out_date_iso
    - currency, base_monthly, month_days, days_lived, per_day, prorated_current, next_month, total
    - explanation[], used_rows
    """
    # 1) Get payments table
    data = scrape_booking_payments(booking_id)
    rows = data["rows"]
    cur = _currency_prefix(rows)
    base = _find_base_monthly_rent(rows)           # e.g., 2175

    # 2) Month/day math
    y, m, d = map(int, move_out_date_iso.split("-"))
    days_in_month = calendar.monthrange(y, m)[1]
    days_lived = d  # your rule: use selected day number

    per_day = (base / Decimal(days_in_month)).quantize(MONEY_Q, rounding=ROUND_HALF_UP)
    prorated_current = (per_day * days_lived).quantize(MONEY_Q, rounding=ROUND_HALF_UP)
    next_month = base.quantize(MONEY_Q, rounding=ROUND_HALF_UP)
    total = (prorated_current + next_month).quantize(MONEY_Q, rounding=ROUND_HALF_UP)

    explanation = [
        f"Base monthly rent (from schedule): {cur}{base:,}",
        f"Selected move-out date: {move_out_date_iso} → month has {days_in_month} days; counting {days_lived} days.",
        f"Daily price = {cur}{base:,} ÷ {days_in_month} = {cur}{per_day:,}",
        f"Prorated for {days_lived} day(s): {cur}{per_day:,} × {days_lived} = {cur}{prorated_current:,}",
        f"Add next full month per policy: {cur}{next_month:,}",
        f"Total cancellation amount = {cur}{total:,}",
    ]

    return {
        "booking_id": booking_id,
        "move_out_date_iso": move_out_date_iso,
        "currency": cur,
        "base_monthly": float(base),
        "month_days": days_in_month,
        "days_lived": days_lived,
        "per_day": float(per_day),
        "prorated_current": float(prorated_current),
        "next_month": float(next_month),
        "total": float(total),
        "explanation": explanation,
        "used_rows": rows,
    }

# --- optional: email ---------------------------------------------------------
SMTP_SERVER = os.getenv("QUOTE_SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("QUOTE_SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("QUOTE_SENDER_EMAIL", "")
SENDER_PASSWORD = os.getenv("QUOTE_SENDER_PASSWORD", "")

def email_moveout_quote(to_addr: str, booking_id: str, move_out_date_iso: str) -> None:
    """Compute and email a human-readable quote."""
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart

    if not (SENDER_EMAIL and SENDER_PASSWORD):
        raise RuntimeError("Email sender not configured. Set QUOTE_SENDER_EMAIL and QUOTE_SENDER_PASSWORD.")

    calc = compute_moveout_quote(booking_id, move_out_date_iso)
    cur = calc["currency"]

    lines = [
        f"Booking: {calc['booking_id']}",
        f"Move-out date: {calc['move_out_date_iso']}",
        f"Base monthly rent: {cur}{calc['base_monthly']:,.2f}",
        f"Month days: {calc['month_days']}, Days counted: {calc['days_lived']}",
        f"Daily price: {cur}{calc['per_day']:,.2f}",
        f"Prorated this month: {cur}{calc['prorated_current']:,.2f}",
        f"Next month (policy): {cur}{calc['next_month']:,.2f}",
        f"TOTAL: {cur}{calc['total']:,.2f}",
        "",
        "If you agree and want to proceed, submit your cancellation here:",
        "https://forms.gle/9zCM5QBLFnTunuT79",
    ]
    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = to_addr
    msg["Subject"] = f"Cancellation estimate for booking {calc['booking_id']}"
    msg.attach(MIMEText("\n".join(lines), "plain", "utf-8"))

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(SENDER_EMAIL, SENDER_PASSWORD)
    server.sendmail(SENDER_EMAIL, [to_addr], msg.as_string())
    server.quit()

# --- optional CLI ------------------------------------------------------------
if __name__ == "__main__":
    import argparse, json
    p = argparse.ArgumentParser()
    p.add_argument("--booking-id", required=True)
    p.add_argument("--move-out-date", required=True, help="YYYY-MM-DD")
    p.add_argument("--email", help="if provided, send quote to this address")
    args = p.parse_args()

    out = compute_moveout_quote(args.booking_id, args.move_out_date)
    print(json.dumps(out, indent=2))
    if args.email:
        email_moveout_quote(args.email, args.booking_id, args.move_out_date)
        print("Email sent.")
