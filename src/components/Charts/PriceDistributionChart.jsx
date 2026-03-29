import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import ChartShell from "./ChartShell";

function TooltipCard({ active, payload }) {
  if (!active || !payload?.length) return null;
  const item = payload[0].payload;
  return (
    <div className="chart-tooltip">
      <p className="text-sm font-semibold text-white">Price bucket</p>
      <p className="mt-1 text-sm text-violet-200">{item.bucket} USD</p>
      <p className="mt-2 text-lg font-semibold text-cyan">{item.count} listings</p>
    </div>
  );
}

export default function PriceDistributionChart({ data }) {
  return (
    <ChartShell
      title="Price Distribution"
      description="Gradient histogram curve to reveal where most listings cluster."
    >
      <div className="h-[320px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 16, right: 12, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id="distributionGradient" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor="#8b5cf6" stopOpacity={0.7} />
                <stop offset="55%" stopColor="#67e8f9" stopOpacity={0.42} />
                <stop offset="100%" stopColor="#ec4899" stopOpacity={0.12} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
            <XAxis dataKey="bucket" tick={{ fill: "rgba(255,255,255,0.6)", fontSize: 10 }} axisLine={false} tickLine={false} interval={1} angle={-18} height={54} textAnchor="end" />
            <YAxis tick={{ fill: "rgba(255,255,255,0.6)" }} axisLine={false} tickLine={false} />
            <Tooltip content={<TooltipCard />} />
            <Area type="monotone" dataKey="count" stroke="#c084fc" strokeWidth={2.5} fill="url(#distributionGradient)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </ChartShell>
  );
}
