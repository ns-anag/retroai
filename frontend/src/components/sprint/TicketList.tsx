import { ChevronLeft, ChevronRight, User } from "lucide-react";
import { Badge } from "../ui/Badge.tsx";
import { Button } from "../ui/Button.tsx";
import { Card, CardHeader, CardContent } from "../ui/Card.tsx";
import { Spinner } from "../ui/Spinner.tsx";
import type { SprintIssue, PaginatedResponse } from "../../types/sprint.ts";
import type { BadgeVariant } from "../ui/Badge.tsx";

interface TicketListProps {
  data: PaginatedResponse<SprintIssue> | undefined;
  isLoading: boolean;
  isError: boolean;
  page: number;
  onPageChange: (page: number) => void;
  statusFilter: string;
  onStatusFilterChange: (status: string) => void;
}

const STATUS_BADGE_VARIANT: Record<string, BadgeVariant> = {
  "To Do": "default",
  "In Progress": "warning",
  Done: "success",
};

const PRIORITY_BADGE_VARIANT: Record<string, BadgeVariant> = {
  Highest: "danger",
  High: "danger",
  Medium: "warning",
  Low: "info",
  Lowest: "default",
};

const STATUS_OPTIONS = ["", "To Do", "In Progress", "Done"];

export function TicketList({
  data,
  isLoading,
  isError,
  page,
  onPageChange,
  statusFilter,
  onStatusFilterChange,
}: TicketListProps) {
  const totalPages = data ? Math.ceil(data.total / data.per_page) : 0;

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between flex-wrap gap-4">
          <h3 className="text-sm font-medium text-starlight-300">
            Mission Orders
          </h3>
          <div className="flex gap-2">
            {STATUS_OPTIONS.map((status) => (
              <Button
                key={status || "all"}
                variant={statusFilter === status ? "primary" : "ghost"}
                size="sm"
                onClick={() => onStatusFilterChange(status)}
              >
                {status || "All"}
              </Button>
            ))}
          </div>
        </div>
      </CardHeader>
      <CardContent className="p-0">
        {isLoading && (
          <div className="flex items-center justify-center py-12">
            <Spinner size="lg" />
          </div>
        )}
        {isError && (
          <div className="py-12 text-center text-alert-400">
            System malfunction. Our engineers have been notified.
          </div>
        )}
        {data && data.items.length === 0 && (
          <div className="py-12 text-center text-starlight-400">
            Sector empty. Nothing at these coordinates.
          </div>
        )}
        {data && data.items.length > 0 && (
          <>
            <div className="divide-y divide-space-600/30">
              {data.items.map((issue) => (
                <TicketRow key={issue.id} issue={issue} />
              ))}
            </div>
            {/* Pagination */}
            <div className="flex items-center justify-between px-6 py-3 border-t border-space-600/30">
              <span className="text-xs text-starlight-400">
                {data.total} missions | Page {data.page} of {totalPages}
              </span>
              <div className="flex gap-2">
                <Button
                  variant="ghost"
                  size="sm"
                  disabled={page <= 1}
                  onClick={() => onPageChange(page - 1)}
                  aria-label="Previous page"
                >
                  <ChevronLeft className="h-4 w-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  disabled={page >= totalPages}
                  onClick={() => onPageChange(page + 1)}
                  aria-label="Next page"
                >
                  <ChevronRight className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
}

function TicketRow({ issue }: { issue: SprintIssue }) {
  return (
    <div className="flex items-center gap-4 px-6 py-3 hover:bg-space-700/30 transition-colors">
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <span className="text-xs font-mono text-nebula-400 shrink-0">
            {issue.issue_key}
          </span>
          <span className="text-sm text-starlight-200 truncate">
            {issue.summary}
          </span>
        </div>
      </div>
      <div className="flex items-center gap-2 shrink-0">
        <Badge variant={STATUS_BADGE_VARIANT[issue.status_category] ?? "default"}>
          {issue.status}
        </Badge>
        {issue.priority && (
          <Badge variant={PRIORITY_BADGE_VARIANT[issue.priority] ?? "default"}>
            {issue.priority}
          </Badge>
        )}
        {issue.assignee_name && (
          <div className="flex items-center gap-1 text-xs text-starlight-400">
            <User className="h-3 w-3" />
            <span className="max-w-[100px] truncate">{issue.assignee_name}</span>
          </div>
        )}
      </div>
    </div>
  );
}
