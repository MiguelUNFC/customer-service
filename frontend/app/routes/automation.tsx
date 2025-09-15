import { useState } from "react";

const SHEET_URL =
  "https://docs.google.com/spreadsheets/d/1qjYij1lCZZ05HyucLHuMx7Sl1Zp1jO1hBAscDRUpMk4/edit?gid=1029573794#gid=1029573794";

const API_URL = (import.meta as any).env?.VITE_API_URL || "http://127.0.0.1:8000";
const RUN_ENDPOINT = `${API_URL}/api/run-automation/`;
const MONDAY_ENDPOINT = `${API_URL}/api/run-monday/`;
const CAPREIT_ENDPOINT = `${API_URL}/api/run-capreit/`;

type Status = "idle" | "running" | "ok" | "error";

export default function Automation() {
  const [statusMain, setStatusMain] = useState<Status>("idle");
  const [messageMain, setMessageMain] = useState("");

  const [statusMonday, setStatusMonday] = useState<Status>("idle");
  const [messageMonday, setMessageMonday] = useState("");

  const [statusCapreit, setStatusCapreit] = useState<Status>("idle");
  const [messageCapreit, setMessageCapreit] = useState("");

  const run = async (
    endpoint: string,
    setStatus: (s: Status) => void,
    setMessage: (m: string) => void
  ) => {
    try {
      setStatus("running");
      setMessage("Starting…");
      const res = await fetch(endpoint, { method: "POST" });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data?.detail || `HTTP ${res.status}`);
      setStatus("ok");
      setMessage(data?.detail || "Process started.");
    } catch (e: any) {
      setStatus("error");
      setMessage(e?.message || "Failed to start");
    }
  };

  return (
    <main className="max-w-5xl mx-auto px-4 py-12">
      <h1 className="text-3xl sm:text-4xl font-bold">Run Automations</h1>
      <p className="mt-2 text-hh-gray">Open the sheet or trigger a workflow.</p>

      {/* Sheet link */}
      <a
        href={SHEET_URL}
        target="_blank"
        rel="noopener noreferrer"
        className="mt-8 inline-flex items-center justify-center rounded-2xl px-6 py-4 text-lg font-semibold bg-white border border-gray-200 hover:border-[#27C2B5] hover:shadow transition"
      >
        Support Task Toronto 📄
      </a>

      {/* Buttons row */}
      <div className="mt-6 grid grid-cols-1 sm:grid-cols-3 gap-4">
        {/* Button: Main Automation (final.py) */}
        <button
          onClick={() => run(RUN_ENDPOINT, setStatusMain, setMessageMain)}
          disabled={statusMain === "running"}
          className={`rounded-2xl px-8 py-4 text-lg font-semibold text-white bg-[#27C2B5] transition ${
            statusMain === "running" ? "opacity-70 cursor-wait" : "hover:opacity-95"
          }`}
        >
          {statusMain === "running" ? "Running…" : "Medallion Automation"}
        </button>

        {/* Button: Monday (monday.py) */}
        <button
          onClick={() => run(MONDAY_ENDPOINT, setStatusMonday, setMessageMonday)}
          disabled={statusMonday === "running"}
          className={`rounded-2xl px-8 py-4 text-lg font-semibold text-white bg-[#2563eb] transition ${
            statusMonday === "running" ? "opacity-70 cursor-wait" : "hover:opacity-95"
          }`}
        >
          {statusMonday === "running" ? "Running…" : "Run Monday Script"}
        </button>

        {/* Button: CAPREIT (capreit_portal_min.py) */}
        <button
          onClick={() => run(CAPREIT_ENDPOINT, setStatusCapreit, setMessageCapreit)}
          disabled={statusCapreit === "running"}
          className={`rounded-2xl px-8 py-4 text-lg font-semibold text-white transition ${
            statusCapreit === "running" ? "opacity-70 cursor-wait" : "hover:opacity-95"
          }`}
          style={{ backgroundColor: "#5578AA" }}
        >
          {statusCapreit === "running" ? "Running…" : "Run CAPREIT Login"}
        </button>
      </div>

      {/* Status cards */}
      {statusMain !== "idle" && (
        <div
          className={`mt-6 rounded-xl border p-4 text-sm ${
            statusMain === "ok"
              ? "border-green-200 bg-green-50 text-green-800"
              : statusMain === "error"
              ? "border-red-200 bg-red-50 text-red-800"
              : "border-gray-200 bg-white text-gray-700"
          }`}
        >
          <strong>Main Automation:</strong> {messageMain}
        </div>
      )}

      {statusMonday !== "idle" && (
        <div
          className={`mt-4 rounded-xl border p-4 text-sm ${
            statusMonday === "ok"
              ? "border-green-200 bg-green-50 text-green-800"
              : statusMonday === "error"
              ? "border-red-200 bg-red-50 text-red-800"
              : "border-gray-200 bg-white text-gray-700"
          }`}
        >
          <strong>Monday Script:</strong> {messageMonday}
        </div>
      )}

      {statusCapreit !== "idle" && (
        <div
          className={`mt-4 rounded-xl border p-4 text-sm ${
            statusCapreit === "ok"
              ? "border-green-200 bg-green-50 text-green-800"
              : statusCapreit === "error"
              ? "border-red-200 bg-red-50 text-red-800"
              : "border-gray-200 bg-white text-gray-700"
          }`}
        >
          <strong>CAPREIT:</strong> {messageCapreit}
        </div>
      )}
    </main>
  );
}
