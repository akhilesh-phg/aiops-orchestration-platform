import { TeamDetailPanel } from "@/components/organization/team-detail-panel";

export default async function TeamDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <TeamDetailPanel teamId={id} />;
}
