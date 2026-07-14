export default function PrivacyPage() {
  return (
    <main className="mx-auto max-w-3xl space-y-6 p-8 text-slate-200">
      <h1 className="text-3xl font-semibold text-white">Privacy Notice</h1>
      <p>
        This notice describes how we collect, use, and protect personal data in the AIOps Orchestration
        Platform. It aligns with SOC 2 Privacy TSC (P1–P8) and GDPR Articles 13–14.
      </p>
      <section>
        <h2 className="text-xl font-medium text-white">Your rights</h2>
        <ul className="list-disc space-y-1 pl-6">
          <li>Access, rectification, erasure, restriction, portability, and objection</li>
          <li>Consent withdrawal via the consent portal</li>
          <li>Automated decision opt-out</li>
        </ul>
      </section>
      <section>
        <h2 className="text-xl font-medium text-white">Subprocessors</h2>
        <p>
          Current subprocessors are published at{" "}
          <code className="text-indigo-300">/api/v1/vendors/public/subprocessors</code>.
        </p>
      </section>
      <p className="text-sm text-slate-500">
        Full SOC 2 privacy mapping: docs/compliance/soc2/privacy-notice.md
      </p>
    </main>
  );
}
