import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "../lib/api-client.ts";
import type { Sprint, SprintIssue, PaginatedResponse } from "../types/sprint.ts";

export function useSyncSprint() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({
      boardId,
      sprintId,
    }: {
      boardId: string;
      sprintId: string;
    }) =>
      apiFetch<Sprint>(
        `/api/sprints/sync?board_id=${boardId}&sprint_id=${sprintId}`,
      ),
    onSuccess: (data) => {
      queryClient.setQueryData(["sprint", data.id], data);
    },
  });
}

export function useSprintIssues(
  sprintId: string,
  options: { page?: number; perPage?: number; statusCategory?: string } = {},
) {
  const { page = 1, perPage = 50, statusCategory } = options;
  const params = new URLSearchParams({
    page: String(page),
    per_page: String(perPage),
  });
  if (statusCategory) params.set("status_category", statusCategory);

  return useQuery({
    queryKey: ["sprint-issues", sprintId, page, perPage, statusCategory],
    queryFn: () =>
      apiFetch<PaginatedResponse<SprintIssue>>(
        `/api/sprints/${sprintId}/issues?${params}`,
      ),
    enabled: !!sprintId,
  });
}
