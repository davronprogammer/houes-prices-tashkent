import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import ChartShell from "./ChartShell";
import { formatCurrency } from "../../lib/formatters";

function TooltipCard({ active, payload }) {
  if (!active || !payload?.length) return null;
  const item = payload[0].payload;
  return (
    <div className="chart-tooltip">
      <p className="text-sm font-semibold text-white">{item.year}</p>
      <p className="mt-2 text-lg font-semibold text-violet-300">{formatCurrency(item.averagePrice)}</p>
      <p className="text-sm text-white/55">{item.listings} listings</p>
    </div>
  );
}

export default function YearlyTrendChart({ data, roomFilterLabel }) {
  return (
    <ChartShell
      title="Yearly Trend"
      description={`Smooth rent trend across years${roomFilterLabel ? ` for ${roomFilterLabel}` : ""}. Animates with every filter change.`}
    >
      <div className="h-[340px]">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 16, right: 12, left: 0, bottom: 0 }}>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
            <XAxis dataKey="year" tick={{ fill: "rgba(255,255,255,0.6)" }} axisLine={false} tickLine={false} />
            <YAxis tickFormatter={(value) => `$${value}`} tick={{ fill: "rgba(255,255,255,0.6)" }} axisLine={false} tickLine={false} />
            <Tooltip content={<TooltipCard />} />
            <Line
              type="monotone"
              dataKey="averagePrice"
              stroke="#67e8f9"
              strokeWidth={3}
              dot={{ r: 4, fill: "#67e8f9", stroke: "#07030f", strokeWidth: 2 }}
              activeDot={{ r: 6, fill: "#ec4899", stroke: "#fff", strokeWidth: 1.5 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </ChartShell>
  );
}
