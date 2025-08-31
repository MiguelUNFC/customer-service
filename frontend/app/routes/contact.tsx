export default function Contact() {
  return (
    <main className="max-w-6xl mx-auto px-4 py-12">
      <h2 className="text-3xl font-bold">Contact</h2>
      <p className="mt-3 text-hh-gray">Reach out to the ops/dev team.</p>

      <form className="mt-8 grid gap-4 max-w-xl">
        <input className="border border-gray-300 rounded-xl px-4 py-3" placeholder="Your name" />
        <input className="border border-gray-300 rounded-xl px-4 py-3" placeholder="Email" />
        <textarea rows={5} className="border border-gray-300 rounded-xl px-4 py-3" placeholder="How can we help?"></textarea>
        <button type="button" className="rounded-xl px-5 py-3 bg-hh-teal text-white font-semibold hover:opacity-90">
          Send
        </button>
      </form>
    </main>
  );
}
