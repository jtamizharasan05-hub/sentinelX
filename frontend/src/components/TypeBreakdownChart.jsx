import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const TYPE_COLORS = {
  ip: "#2dd98a",
  domain: "#63ffb8",
  url: "#f3c94b",
  hash: "#ff9a3d",
};

export default function TypeBreakdownChart({ byType = {} }) {
  const data = Object.entries(byType).map(([type, count]) => ({
    type: type.toUpperCase(),
    count,
    fill: TYPE_COLORS[type] || "#4c5568",
  }));

  if (data.length === 0) {
    return (
      <div className="h-[180px] flex items-center justify-center text-xs font-mono text-ink-faint">
        No searches yet.
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={180}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
        <XAxis
          dataKey="type"
          tick={{ fill: "#4c5568", fontSize: 10, fontFamily: "IBM Plex Mono" }}
          axisLine={{ stroke: "#232c3d" }}
          tickLine={false}
        />
        <YAxis
          allowDecimals={false}
          tick={{ fill: "#4c5568", fontSize: 10, fontFamily: "IBM Plex Mono" }}
          axisLine={false}
          tickLine={false}
          width={28}
        />
        <Tooltip
          cursor={{ fill: "rgba(45,217,138,0.06)" }}
          contentStyle={{
            background: "#161d2b",
            border: "1px solid #232c3d",
            borderRadius: 8,
            fontSize: 12,
            fontFamily: "IBM Plex Mono",
          }}
          labelStyle={{ color: "#8b96a8" }}
        />
        <Bar dataKey="count" radius={[4, 4, 0, 0]}>
          {data.map((entry) => (
            <Cell key={entry.type} fill={entry.fill} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
