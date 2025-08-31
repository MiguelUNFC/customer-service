export default function Footer() {
  return (
    <footer className="mt-16">
      <div className="w-full bg-[#0F1112] text-white">
        <div className="max-w-6xl mx-auto px-4 py-6 text-sm flex flex-col sm:flex-row items-center justify-between gap-2">
          <p>© {new Date().getFullYear()} Harrington Housing — Internal Tools</p>
          <p className="text-[#27C2B5]">Built with love & automation ⚙️</p>
        </div>
      </div>
    </footer>
  );
}
