import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function TrendChart({ data = [] }) {
  if (data.length < 2) {
    return (
      <div className="h-[180px] flex items-center justify-center text-xs font-mono text-ink-faint">
        Run a few more lookups to see a trend line.
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={180}>
      <LineChart data={data} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
        <XAxis
          dataKey="label"
          tick={{ fill: "#4c5568", fontSize: 10, fontFamily: "IBM Plex Mono" }}
          axisLine={{ stroke: "#232c3d" }}
          tickLine={false}
        />
        <YAxis
          domain={[0, 100]}
          tick={{ fill: "#4c5568", fontSize: 10, fontFamily: "IBM Plex Mono" }}
          axisLine={false}
          tickLine={false}
          width={28}
        />
        <Tooltip
          contentStyle={{
            background: "#161d2b",
            border: "1px solid #232c3d",
            borderRadius: 8,
            fontSize: 12,
            fontFamily: "IBM Plex Mono",
          }}
          labelStyle={{ color: "#8b96a8" }}
          formatter={(val, _name, item) => [val, item.payload.value]}
        />
        <Line
          type="monotone"
          dataKey="score"
          stroke="#2dd98a"
          strokeWidth={2}
          dot={{ r: 3, fill: "#0a0e14", stroke: "#2dd98a", strokeWidth: 2 }}
          activeDot={{ r: 5 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
