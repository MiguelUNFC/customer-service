import { useState } from "react";

const API_URL = (import.meta as any).env?.VITE_API_URL || "http://127.0.0.1:8000";

type Status = "idle" | "running" | "ok" | "error";

type PaymentsRow = { title: string; amount: string; paid: string; due_date: string };
type PaymentsResp = {
  booking_id: string;
  rows: PaymentsRow[];
  totals: { total?: string | null; paid?: string | null; remain?: string | null };
};

type CalcResp = {
  booking_id: string;
  move_out_date_iso: string;
  currency: string;
  base_monthly: number;
  month_days: number;
  days_lived: number;
  per_day: number;
  prorated_current: number;
  next_month: number;
  total: number;
  explanation: string[];
};

export default function Cancellation() {
  const [bookingId, setBookingId] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [message, setMessage] = useState("");
  const [payments, setPayments] = useState<PaymentsResp | null>(null);

  // NEW: calculator state
  const [moveOutDate, setMoveOutDate] = useState("");
  const [calcStatus, setCalcStatus] = useState<Status>("idle");
  const [calcMsg, setCalcMsg] = useState("");
  const [calc, setCalc] = useState<CalcResp | null>(null);
  const [email, setEmail] = useState("");

  const fetchPayments = async () => {
    if (!bookingId.trim()) {
      setStatus("error"); setMessage("Please enter a booking ID."); setPayments(null); return;
    }
    try {
      setStatus("running"); setMessage("Fetching booking payments…"); setPayments(null);
      const res = await fetch(`${API_URL}/api/booking-payments/`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ booking_id: bookingId.trim() }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data?.detail || `HTTP ${res.status}`);
      setStatus("ok"); setMessage("Payments fetched."); setPayments(data);
    } catch (e: any) {
      setStatus("error"); setMessage(e?.message || "Lookup failed."); setPayments(null);
    }
  };

  const calcMoveout = async () => {
    if (!bookingId.trim() || !moveOutDate) {
      setCalcStatus("error"); setCalcMsg("Booking ID and move-out date are required."); setCalc(null); return;
    }
    try {
      setCalcStatus("running"); setCalcMsg("Calculating…"); setCalc(null);
      const res = await fetch(`${API_URL}/api/calc-moveout/`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ booking_id: bookingId.trim(), move_out_date: moveOutDate }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data?.detail || `HTTP ${res.status}`);
      setCalcStatus("ok"); setCalcMsg("Calculation complete."); setCalc(data);
    } catch (e: any) {
      setCalcStatus("error"); setCalcMsg(e?.message || "Calculation failed."); setCalc(null);
    }
  };

  const emailQuote = async () => {
    if (!calc || !email.trim()) { setCalcStatus("error"); setCalcMsg("Enter an email first."); return; }
    try {
      setCalcStatus("running"); setCalcMsg("Sending email…");
      const res = await fetch(`${API_URL}/api/email-moveout-quote/`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ booking_id: bookingId.trim(), move_out_date: moveOutDate, email }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data?.detail || `HTTP ${res.status}`);
      setCalcStatus("ok"); setCalcMsg("Email sent.");
    } catch (e: any) {
      setCalcStatus("error"); setCalcMsg(e?.message || "Email failed.");
    }
  };

  const money = (cur: string, n: number | undefined) =>
    n === undefined ? "—" : `${cur}${n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

  return (
    <main className="max-w-5xl mx-auto px-4 py-12">
      <h1 className="text-3xl sm:text-4xl font-bold">Cancellation Request Form</h1>
      <p className="mt-2 text-hh-gray">Look up a booking, then calculate move-out fees.</p>

      {/* Spreadsheet link + CSV */}
      <a
        href="https://docs.google.com/forms/d/e/1FAIpQLSe9OEXLuFMRwPuuOffrP7gxIbjs3iM19y2ZXmnmhTmHO_k7Vg/viewform"
        target="_blank" rel="noopener noreferrer"
        className="mt-8 inline-flex items-center justify-center rounded-2xl px-6 py-4 text-lg font-semibold bg-white border border-gray-200 hover:border-[#27C2B5] hover:shadow transition"
      >
        Cancellation Request Form 📄
      </a>

      {/* Booking ID search */}
      <div className="mt-10 rounded-2xl border border-gray-200 p-5 bg-white">
        <label className="block text-sm font-medium text-gray-700">What’s your booking ID?</label>
        <div className="mt-2 flex gap-3">
          <input value={bookingId} onChange={(e)=>setBookingId(e.target.value)}
            placeholder="Enter booking ID"
            className="flex-1 rounded-xl border border-gray-300 px-4 py-3 focus:outline-none focus:ring-2 focus:ring-[#27C2B5]" />
          <button onClick={fetchPayments} disabled={status==="running"}
            className={`rounded-xl px-6 py-3 text-white font-semibold bg-black transition ${status==="running" ? "opacity-70 cursor-wait":"hover:opacity-90"}`}>
            {status==="running" ? "Searching…" : "Search"}
          </button>
          {payments && (
            <a href={`${API_URL}/api/booking-payments/csv?booking_id=${encodeURIComponent(payments.booking_id)}`}
               className="rounded-xl px-6 py-3 font-semibold border border-gray-300 hover:border-[#27C2B5]">
              Download CSV
            </a>
          )}
        </div>

        {/* Payments table */}
        {status!=="idle" && (
          <div className={`mt-4 rounded-xl border p-4 text-sm ${
              status==="ok" ? "border-green-200 bg-green-50 text-green-800"
            : status==="error" ? "border-red-200 bg-red-50 text-red-800"
            : "border-gray-200 bg-white text-gray-700"}`}>
            <div className="font-medium">{message}</div>
            {payments && (
              <div className="mt-4 overflow-x-auto">
                <table className="min-w-full text-sm">
                  <thead><tr className="text-left border-b">
                    <th className="py-2 pr-4">Title</th><th className="py-2 pr-4">Amount</th>
                    <th className="py-2 pr-4">Paid</th><th className="py-2 pr-4">Due Date</th>
                  </tr></thead>
                  <tbody>
                    {payments.rows.map((r,i)=>(
                      <tr key={i} className="border-b last:border-0">
                        <td className="py-2 pr-4">{r.title}</td>
                        <td className="py-2 pr-4">{r.amount}</td>
                        <td className="py-2 pr-4">{r.paid}</td>
                        <td className="py-2 pr-4">{r.due_date}</td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr><td className="py-2 font-semibold">Total</td><td className="py-2">{payments.totals.total ?? "—"}</td></tr>
                    <tr><td className="py-2 font-semibold">Paid</td><td className="py-2">{payments.totals.paid ?? "—"}</td></tr>
                    <tr><td className="py-2 font-semibold">Remain</td><td className="py-2">{payments.totals.remain ?? "—"}</td></tr>
                  </tfoot>
                </table>
              </div>
            )}
          </div>
        )}

        {/* Move-out calculator */}
        <div className="mt-6 border-t pt-6">
          <label className="block text-sm font-medium text-gray-700">When do you want to move out?</label>
          <div className="mt-2 flex gap-3 items-center">
            <input type="date" value={moveOutDate} onChange={(e)=>setMoveOutDate(e.target.value)}
              className="rounded-xl border border-gray-300 px-4 py-3 focus:outline-none focus:ring-2 focus:ring-[#27C2B5]" />
            <button onClick={calcMoveout} disabled={calcStatus==="running"}
              className={`rounded-xl px-6 py-3 text-white font-semibold bg-[#27C2B5] transition ${calcStatus==="running" ? "opacity-70 cursor-wait":"hover:opacity-90"}`}>
              {calcStatus==="running" ? "Calculating…" : "Calculate"}
            </button>
          </div>

          {calcStatus!=="idle" && (
            <div className={`mt-4 rounded-xl border p-4 text-sm ${
                calcStatus==="ok" ? "border-green-200 bg-green-50 text-green-800"
              : calcStatus==="error" ? "border-red-200 bg-red-50 text-red-800"
              : "border-gray-200 bg-white text-gray-700"}`}>
              <div className="font-medium">{calcMsg}</div>

              {calc && (
                <div className="mt-3 space-y-2">
                  <ul className="list-disc pl-5 space-y-1">
                    {calc.explanation.map((line, i)=> (<li key={i}>{line}</li>))}
                  </ul>

                  <div className="mt-3 font-semibold">
                    Total due: {money(calc.currency, calc.total)}
                  </div>

                  <div className="mt-4 flex flex-wrap gap-3 items-center">
                    <input type="email" placeholder="your@email.com" value={email}
                      onChange={(e)=>setEmail(e.target.value)}
                      className="rounded-xl border border-gray-300 px-4 py-3 focus:outline-none focus:ring-2 focus:ring-[#27C2B5]" />
                    <button onClick={emailQuote}
                      className="rounded-xl px-6 py-3 text-white font-semibold bg-black hover:opacity-90">
                      Email me this
                    </button>

                    <a
                      href="https://forms.gle/9zCM5QBLFnTunuT79"
                      target="_blank" rel="noopener noreferrer"
                      className="rounded-xl px-6 py-3 font-semibold border border-gray-300 hover:border-[#27C2B5]"
                    >
                      Submit cancellation form
                    </a>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
x 