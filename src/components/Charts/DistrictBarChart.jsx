import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import ChartShell from "./ChartShell";
import { formatCurrency } from "../../lib/formatters";

const COLORS = ["#8b5cf6", "#a855f7", "#c084fc", "#67e8f9", "#22d3ee", "#ec4899"];

function TooltipCard({ active, payload }) {
  if (!active || !payload?.length) return null;
  const item = payload[0].payload;

  return (
    <div className="chart-tooltip">
      <p className="text-sm font-semibold text-white">{item.district}</p>
      <p className="mt-2 text-xs uppercase tracking-[0.2em] text-white/45">Average rent</p>
      <p className="text-lg font-semibold text-cyan">{formatCurrency(item.averagePrice)}</p>
      <p className="mt-1 text-sm text-white/55">{item.listings} listings</p>
    </div>
  );
}

export default function DistrictBarChart({ data, sortOrder, onSortChange }) {
  return (
    <ChartShell
      title="District Prices"
      description="Average monthly rent by district, sortable in real time for premium and affordability scans."
      action={
        <button
          type="button"
          onClick={() => onSortChange(sortOrder === "desc" ? "asc" : "desc")}
          className="rounded-full border border-white/10 bg-white/5 px-4 py-2 text-sm text-white/72 transition hover:bg-white/10 hover:text-white"
        >
          Sort: {sortOrder === "desc" ? "High to low" : "Low to high"}
        </button>
      }
    >
      <div className="h-[360px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 16, right: 10, left: 0, bottom: 0 }}>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
            <XAxis dataKey="district" tick={{ fill: "rgba(255,255,255,0.6)", fontSize: 11 }} axisLine={false} tickLine={false} angle={-24} height={62} textAnchor="end" />
            <YAxis tickFormatter={(value) => `$${value}`} tick={{ fill: "rgba(255,255,255,0.6)", fontSize: 11 }} axisLine={false} tickLine={false} />
            <Tooltip content={<TooltipCard />} cursor={{ fill: "rgba(255,255,255,0.04)" }} />
            <Bar dataKey="averagePrice" radius={[12, 12, 0, 0]}>
              {data.map((entry, index) => (
                <Cell key={entry.district} fill={COLORS[index % COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </ChartShell>
  );
}
