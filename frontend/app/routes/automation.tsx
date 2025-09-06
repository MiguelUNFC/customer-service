import { useState } from "react";

const SHEET_URL =
  "https://docs.google.com/spreadsheets/d/1qjYij1lCZZ05HyucLHuMx7Sl1Zp1jO1hBAscDRUpMk4/edit?gid=1029573794#gid=1029573794";

const API_URL = (import.meta as any).env?.VITE_API_URL || "http://127.0.0.1:8000";
const RUN_ENDPOINT = `${API_URL}/api/run-automation/`;

export default function Automation() {
  const [status, setStatus] = useState<"idle" | "running" | "ok" | "error">("idle");
  const [message, setMessage] = useState("");

  const runAutomation = async () => {
    try {
      setStatus("running");
      setMessage("Starting…");
      const res = await fetch(RUN_ENDPOINT, { method: "POST" });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data?.detail || `HTTP ${res.status}`);
      setStatus("ok");
      setMessage(data?.detail || "Automation started.");
    } catch (e: any) {
      setStatus("error");
      setMessage(e?.message || "Failed to start");
    }
  };

  return (
    <main className="max-w-5xl mx-auto px-4 py-12">
      <h1 className="text-3xl sm:text-4xl font-bold">Run Automation</h1>
      <p className="mt-2 text-hh-gray">Open the sheet or trigger the workflow.</p>

      <a
        href={SHEET_URL}
        target="_blank"
        rel="noopener noreferrer"
        className="mt-8 inline-flex items-center justify-center rounded-2xl px-6 py-4 text-lg font-semibold bg-white border border-gray-200 hover:border-[#27C2B5] hover:shadow transition"
      >
        Support Task Toronto 📄
      </a>

      <div className="mt-6">
        <button
          onClick={runAutomation}
          disabled={status === "running"}
          className={`rounded-2xl px-8 py-4 text-lg font-semibold text-white bg-[#27C2B5] transition ${
            status === "running" ? "opacity-70 cursor-wait" : "hover:opacity-95"
          }`}
        >
          {status === "running" ? "Running…" : "Run the Automation"}
        </button>
      </div>

      {status !== "idle" && (
        <div
          className={`mt-6 rounded-xl border p-4 text-sm ${
            status === "ok"
              ? "border-green-200 bg-green-50 text-green-800"
              : status === "error"
              ? "border-red-200 bg-red-50 text-red-800"
              : "border-gray-200 bg-white text-gray-700"
          }`}
        >
          {message}
        </div>
      )}
    </main>
  );
}
