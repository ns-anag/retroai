import { useState } from "react";
import { Radar, Rocket } from "lucide-react";
import { Button } from "../../components/ui/Button.tsx";
import { Input } from "../../components/ui/Input.tsx";
import { Card, CardContent } from "../../components/ui/Card.tsx";
import { Spinner } from "../../components/ui/Spinner.tsx";
import { SprintSummary } from "../../components/sprint/SprintSummary.tsx";
import { TicketList } from "../../components/sprint/TicketList.tsx";
import { useSyncSprint, useSprintIssues } from "../../api/sprints.ts";
import type { Sprint } from "../../types/sprint.ts";

export function SprintSelectPage() {
  const [boardId, setBoardId] = useState("14955");
  const [sprintId, setSprintId] = useState("57582");
  const [syncedSprint, setSyncedSprint] = useState<Sprint | null>(null);
  const [issuesPage, setIssuesPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");

  const syncMutation = useSyncSprint();
  const issuesQuery = useSprintIssues(
    syncedSprint?.id ?? "",
    {
      page: issuesPage,
      perPage: 50,
      statusCategory: statusFilter || undefined,
    },
  );

  function handleSync() {
    syncMutation.mutate(
      { boardId, sprintId },
      { onSuccess: (data) => setSyncedSprint(data) },
    );
  }

  function handleStatusFilterChange(status: string) {
    setStatusFilter(status);
    setIssuesPage(1);
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Page header */}
      <div className="flex items-center gap-3 mb-8">
        <Radar className="h-8 w-8 text-nebula-400 animate-pulse-slow" />
        <div>
          <h1 className="text-2xl font-bold text-starlight-100 text-glow">
            Select Mission
          </h1>
          <p className="text-sm text-starlight-400">
            Choose a mission to review in the debrief
          </p>
        </div>
      </div>

      {/* Sprint selector */}
      <Card variant="elevated" className="mb-8">
        <CardContent>
          <div className="flex flex-col sm:flex-row items-end gap-4">
            <Input
              id="board-id"
              label="War Table ID"
              value={boardId}
              onChange={(e) => setBoardId(e.target.value)}
              placeholder="e.g. 14955"
            />
            <Input
              id="sprint-id"
              label="Mission ID"
              value={sprintId}
              onChange={(e) => setSprintId(e.target.value)}
              placeholder="e.g. 57582"
            />
            <Button
              onClick={handleSync}
              disabled={!boardId || !sprintId || syncMutation.isPending}
              size="lg"
            >
              {syncMutation.isPending ? (
                <>
                  <Spinner size="sm" />
                  Scanning...
                </>
              ) : (
                <>
                  <Rocket className="h-4 w-4" />
                  Sync Mission
                </>
              )}
            </Button>
          </div>
          {syncMutation.isError && (
            <p className="mt-3 text-sm text-alert-400">
              Sync failed: {syncMutation.error.message}
            </p>
          )}
        </CardContent>
      </Card>

      {/* Sprint summary + ticket list */}
      {syncedSprint && (
        <div className="space-y-6">
          <SprintSummary sprint={syncedSprint} />
          <TicketList
            data={issuesQuery.data}
            isLoading={issuesQuery.isLoading}
            isError={issuesQuery.isError}
            page={issuesPage}
            onPageChange={setIssuesPage}
            statusFilter={statusFilter}
            onStatusFilterChange={handleStatusFilterChange}
          />
        </div>
      )}

      {/* Empty state */}
      {!syncedSprint && !syncMutation.isPending && (
        <Card variant="outline" className="py-20 text-center">
          <Radar className="h-16 w-16 text-space-500 mx-auto mb-4" />
          <p className="text-starlight-400 text-lg">
            No missions detected
          </p>
          <p className="text-starlight-400/60 text-sm mt-1">
            Check your War Table connection
          </p>
        </Card>
      )}
    </div>
  );
}
