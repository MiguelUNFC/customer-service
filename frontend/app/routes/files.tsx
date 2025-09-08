import { Link } from "react-router";

export default function ImportantLinksCard() {
  return (
    <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm hover:shadow-md transition-shadow">
      <h3 className="text-xl font-semibold text-gray-900">Important Links</h3>
      <p className="mt-2 text-gray-600">Key resources and documents for your convenience.</p>
      <ul className="mt-4 space-y-3">
        <li>
          <a
            href="https://docs.google.com/spreadsheets/d/1YWh3G300BQUYvAz4csomUO3V9hoagh8FVVP99xUaLlA/edit?gid=2089802159#gid=2089802159"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-block w-full px-4 py-2 text-sm font-medium text- bg-hh-teal border border-hh-teal rounded-lg hover:bg-[#27C2B5] hover:border-[#27C2B5] transition-colors duration-200"
          >
            Management Toronto Information
          </a>
        </li>
        <li>
          <a
            href="https://docs.google.com/spreadsheets/d/1hFQ5OAE7PgS7zrwpIO_NWoKHBBSNbDYd/edit?gid=1035753609#gid=1035753609"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-block w-full px-4 py-2 text-sm font-medium text-black bg-hh-teal border border-hh-teal rounded-lg hover:bg-[#27C2B5] hover:border-[#27C2B5] transition-colors duration-200"
          >
            ILCS ALLOCATED
          </a>
        </li>
        <li>
          <a
            href="https://docs.google.com/forms/d/e/1FAIpQLSe9OEXLuFMRwPuuOffrP7gxIbjs3iM19y2ZXmnmhTmHO_k7Vg/viewform"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-block w-full px-4 py-2 text-sm font-medium text-black bg-teal border border-teal rounded-lg hover:bg-[#27C2B5] hover:border-[#27C2B5] transition-colors duration-200"
          >
            Cancellation Request Form
          </a>
        </li>
        <li>
          <a
            href="https://www.harringtonhousing.com/page/cancellation-and-refund-policy"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-block w-full px-4 py-2 text-sm font-medium text-black bg-teal border border-teal rounded-lg hover:bg-[#27C2B5] hover:border-[#27C2B5] transition-colors duration-200"
          >
            Refund Policy
          </a>
        </li>
      </ul>
    </div>
  );
}