import { Link } from "react-router";

export default function Cancellation() {
  return (
    <main className="max-w-5xl mx-auto px-4 py-12">
      <h1 className="text-3xl sm:text-4xl font-bold">Cancellation Request</h1>
      <p className="mt-2 text-hh-gray">Access and manage cancellation requests.</p>

      <a
        href="https://docs.google.com/spreadsheets/d/13RRx6kSQ4CdhdoSVT03jycyDEvc3PsfTLXgWEvfwB4U/edit?gid=1576741725#gid=1576741725"
        target="_blank"
        rel="noopener noreferrer"
        className="mt-8 inline-flex items-center justify-center rounded-2xl px-6 py-4 text-lg font-semibold bg-white border border-gray-200 hover:border-[#27C2B5] hover:shadow transition"
      >
        Cancellation Request Spreadsheet 📄
      </a>
    </main>
  );
}