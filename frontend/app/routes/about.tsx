export default function About() {
  return (
    <main className="max-w-6xl mx-auto px-4 py-12">
      <h2 className="text-3xl font-bold">About</h2>
      <p className="mt-4 text-hh-gray max-w-3xl">
        This internal tool streamlines operations by integrating Selenium automations with a modern web UI.
        Architecture: React (frontend) → Django REST API → Selenium runners & ETL → CSV/DB outputs for dashboards.
      </p>
      <ul className="mt-6 list-disc pl-6 space-y-2 text-hh-gray">
        <li>Trigger and monitor automation runs</li>
        <li>Upload/download CSVs & review logs</li>
        <li>Authentication & roles (coming soon)</li>
      </ul>
    </main>
  );
}
