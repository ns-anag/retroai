import { useParams } from "react-router-dom";
import { Radar } from "lucide-react";

export function RetroSessionPage() {
  const { retroId } = useParams<{ retroId: string }>();

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-8">
        <Radar className="h-8 w-8 text-nebula-400" />
        <div>
          <h1 className="text-2xl font-bold text-starlight-100 text-glow">
            Post-Mission Debrief
          </h1>
          <p className="text-sm text-starlight-400">
            Session {retroId}
          </p>
        </div>
      </div>

      {/* Placeholder — retro card board will be built in Phase 3 (RET-4 dependency) */}
      <div className="rounded-xl border border-space-600/30 py-20 text-center">
        <p className="text-starlight-400">
          Retro session UI will be implemented after backend CRUD is ready
        </p>
      </div>
    </div>
  );
}
