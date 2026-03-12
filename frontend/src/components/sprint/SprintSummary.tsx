import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { Shield, Target, Swords, Trophy } from "lucide-react";
import { Card, CardHeader, CardContent } from "../ui/Card.tsx";
import type { Sprint } from "../../types/sprint.ts";

interface SprintSummaryProps {
  sprint: Sprint;
}

const STATUS_COLORS: Record<string, string> = {
  "To Do": "#64748b",
  "In Progress": "#f59e0b",
  Done: "#10b981",
};

const CHART_COLORS = ["#6366f1", "#818cf8", "#a78bfa", "#c4b5fd", "#ddd6fe"];

export function SprintSummary({ sprint }: SprintSummaryProps) {
  const statusData = Object.entries(sprint.stats.by_status).map(
    ([name, value]) => ({ name, value }),
  );
  const typeData = Object.entries(sprint.stats.by_type).map(
    ([name, value]) => ({ name, value }),
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <Swords className="h-6 w-6 text-nebula-400" />
        <div>
          <h2 className="text-xl font-semibold text-starlight-100">
            {sprint.name}
          </h2>
          <p className="text-sm text-starlight-400">
            {sprint.state === "active" ? "Mission in progress" : "Mission complete"} | Synced{" "}
            {new Date(sprint.fetched_at).toLocaleString()}
          </p>
        </div>
      </div>

      {/* Stat cards row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          icon={<Target className="h-5 w-5 text-nebula-400" />}
          label="Total Objectives"
          value={sprint.stats.total}
        />
        <StatCard
          icon={<Trophy className="h-5 w-5 text-plasma-400" />}
          label="Victories"
          value={sprint.stats.by_status["Done"] ?? 0}
        />
        <StatCard
          icon={<Swords className="h-5 w-5 text-warning-400" />}
          label="In Combat"
          value={sprint.stats.by_status["In Progress"] ?? 0}
        />
        <StatCard
          icon={<Shield className="h-5 w-5 text-starlight-400" />}
          label="Completion"
          value={`${sprint.stats.completion_pct.toFixed(1)}%`}
        />
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card>
          <CardHeader>
            <h3 className="text-sm font-medium text-starlight-300">
              Status Breakdown
            </h3>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={statusData}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={80}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {statusData.map((entry) => (
                    <Cell
                      key={entry.name}
                      fill={STATUS_COLORS[entry.name] ?? "#6366f1"}
                    />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#1a2340",
                    border: "1px solid rgba(99,102,241,0.3)",
                    borderRadius: "8px",
                    color: "#e2e8f0",
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="flex justify-center gap-4 mt-2">
              {statusData.map((entry) => (
                <div key={entry.name} className="flex items-center gap-2 text-xs">
                  <div
                    className="h-2.5 w-2.5 rounded-full"
                    style={{
                      backgroundColor: STATUS_COLORS[entry.name] ?? "#6366f1",
                    }}
                  />
                  <span className="text-starlight-400">
                    {entry.name} ({entry.value})
                  </span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <h3 className="text-sm font-medium text-starlight-300">
              Mission Types
            </h3>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={typeData} layout="vertical">
                <XAxis type="number" stroke="#64748b" fontSize={12} />
                <YAxis
                  type="category"
                  dataKey="name"
                  stroke="#94a3b8"
                  fontSize={12}
                  width={80}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#1a2340",
                    border: "1px solid rgba(99,102,241,0.3)",
                    borderRadius: "8px",
                    color: "#e2e8f0",
                  }}
                />
                <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                  {typeData.map((_, i) => (
                    <Cell
                      key={i}
                      fill={CHART_COLORS[i % CHART_COLORS.length]}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode;
  label: string;
  value: number | string;
}) {
  return (
    <Card variant="outline" className="p-4">
      <div className="flex items-center gap-3">
        {icon}
        <div>
          <p className="text-2xl font-bold font-mono text-starlight-100">
            {value}
          </p>
          <p className="text-xs text-starlight-400">{label}</p>
        </div>
      </div>
    </Card>
  );
}
