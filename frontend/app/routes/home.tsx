import { Link } from "react-router";

export default function Index() {
  return (
    <main>
      <section className="bg-gradient-to-b from-white to-hh-light">
        <div className="max-w-6xl mx-auto px-4 py-16">
          <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight">
            Harrington Housing Automation Dashboard
          </h1>
          <p className="mt-4 text-lg text-hh-gray max-w-2xl">
            Trigger automations, review outputs, and keep the team in sync. This UI will
            later connect to our Django + Selenium backend.
          </p>

          <div className="mt-10 grid sm:grid-cols-3 gap-4">
            {/* Run Automation card */}
            <Link
              to="/automation"
              className="group rounded-2xl border border-gray-200 bg-white p-6 hover:shadow-lg hover:border-[#27C2B5] transition"
            >
              <h3 className="text-xl font-semibold group-hover:text-[#27C2B5]">
                Run Automation
              </h3>
              <p className="mt-2 text-hh-gray">
                Execute the maintenance-request workflow.
              </p>
              <span className="mt-4 inline-block text-[#27C2B5] group-hover:translate-x-1 transition">
                Launch →
              </span>
            </Link>

            {/* View Reports card */}
            <Link
              to="/files"
              className="group rounded-2xl border border-gray-200 bg-white p-6 hover:shadow-md transition"
            >
              <h3 className="text-xl font-semibold">View Important Links</h3>
              <p className="mt-2 text-hh-gray">Browse important Excel Spreedsheets</p>
              <span className="mt-4 inline-block text-hh-teal group-hover:translate-x-1 transition">
                Open →
              </span>
            </Link>

            {/* Available Units card */}
            <Link
              to="/cancellation"
              className="group rounded-2xl border border-gray-200 bg-white p-6 hover:shadow-md transition"
            >
              <h3 className="text-xl font-semibold">Cancellation Request</h3>
              <p className="mt-2 text-hh-gray">Execute automate workflow</p>
              <span className="mt-4 inline-block text-hh-teal group-hover:translate-x-1 transition">
                Explore →
              </span>
            </Link>
          </div>
        </div>
      </section>
    </main>
  );
}