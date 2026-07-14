import { ActivityFeed } from "@/components/activity/activity-feed";

export default function ActivityPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Activity Feed</h2>
        <p className="mt-1 text-muted-foreground">
          Real-time platform events from agents, approvals, and system actions
        </p>
      </section>
      <ActivityFeed />
    </div>
  );
}
