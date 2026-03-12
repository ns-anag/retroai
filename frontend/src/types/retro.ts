export type RetroStatus = "draft" | "active" | "completed";
export type CardCategory = "went_well" | "to_improve" | "action_item";

export interface RetroSession {
  id: string;
  sprint_id: string;
  name: string;
  status: RetroStatus;
  created_at: string;
  completed_at: string | null;
}

export interface RetroCard {
  id: string;
  retro_id: string;
  category: CardCategory;
  content: string;
  author_name: string | null;
  votes: number;
  created_at: string;
}
