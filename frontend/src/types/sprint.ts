export interface SprintStats {
  total: number;
  by_status: Record<string, number>;
  by_type: Record<string, number>;
  completion_pct: number;
}

export interface Sprint {
  id: string;
  board_id: string;
  name: string;
  state: "active" | "closed" | "future";
  start_date: string | null;
  end_date: string | null;
  fetched_at: string;
  stats: SprintStats;
}

export interface SprintIssue {
  id: string;
  issue_key: string;
  summary: string;
  status: string;
  status_category: "To Do" | "In Progress" | "Done";
  issue_type: string;
  priority: string | null;
  assignee_name: string | null;
  assignee_email: string | null;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
}
