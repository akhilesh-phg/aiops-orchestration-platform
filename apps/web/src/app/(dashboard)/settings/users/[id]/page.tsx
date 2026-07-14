import { UserDetailPanel } from "@/components/users/user-detail-panel";

export default async function UserDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <UserDetailPanel userId={id} />;
}
