import Link from "next/link";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function getSubprocessors() {
  try {
    const res = await fetch(`${API_URL}/api/v1/vendors/public/subprocessors`, {
      next: { revalidate: 3600 },
    });
    if (!res.ok) return [];
    const data = await res.json();
    return data.subprocessors ?? [];
  } catch {
    return [];
  }
}

export default async function SubprocessorsPage() {
  const subprocessors = await getSubprocessors();

  return (
    <div className="mx-auto max-w-3xl space-y-8 p-8">
      <header>
        <h1 className="text-2xl font-bold">Sub-processors</h1>
        <p className="mt-2 text-muted-foreground">
          Third parties that process personal data on our behalf (GDPR Art. 28).
        </p>
      </header>

      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b">
            <th className="py-2">Name</th>
            <th className="py-2">Category</th>
            <th className="py-2">Region</th>
            <th className="py-2">Purpose</th>
          </tr>
        </thead>
        <tbody>
          {subprocessors.map((v: { name: string; category: string; region?: string }) => (
            <tr key={v.name} className="border-b">
              <td className="py-2">{v.name}</td>
              <td className="py-2">{v.category}</td>
              <td className="py-2">{v.region ?? "—"}</td>
              <td className="py-2">AI orchestration infrastructure</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p className="text-sm text-muted-foreground">
        Subscribe to change notifications:{" "}
        <code>POST /api/v1/public/subprocessors/subscribe?email=...</code>
      </p>

      <Link href="/privacy" className="text-sm text-primary hover:underline">
        Privacy policy →
      </Link>
    </div>
  );
}
