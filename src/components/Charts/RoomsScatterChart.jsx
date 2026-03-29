import { ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis, ZAxis } from "recharts";
import ChartShell from "./ChartShell";
import { formatCurrency } from "../../lib/formatters";

function TooltipCard({ active, payload }) {
  if (!active || !payload?.length) return null;
  const item = payload[0].payload;

  return (
    <div className="chart-tooltip">
      <p className="text-sm font-semibold text-white">{item.district}</p>
      <p className="mt-1 text-sm text-white/60">{item.area} m² apartment</p>
      <p className="mt-2 text-lg font-semibold text-cyan">{formatCurrency(item.y)}</p>
      <p className="text-sm text-white/55">{item.pricePerM2.toFixed(2)} USD/m²</p>
    </div>
  );
}

export default function RoomsScatterChart({ data }) {
  return (
    <ChartShell
      title="Rooms vs Price"
      description="Interactive scatter view sized by apartment area. Great for spotting premium outliers."
    >
      <div className="h-[320px]">
        <ResponsiveContainer width="100%" height="100%">
          <ScatterChart margin={{ top: 16, right: 10, left: 0, bottom: 0 }}>
            <XAxis type="number" dataKey="x" name="Rooms" tick={{ fill: "rgba(255,255,255,0.6)" }} axisLine={false} tickLine={false} />
            <YAxis type="number" dataKey="y" name="Price" tick={{ fill: "rgba(255,255,255,0.6)" }} axisLine={false} tickLine={false} tickFormatter={(value) => `$${value}`} />
            <ZAxis type="number" dataKey="z" range={[60, 480]} />
            <Tooltip cursor={{ strokeDasharray: "3 3" }} content={<TooltipCard />} />
            <Scatter data={data} fill="#8b5cf6" fillOpacity={0.75} />
          </ScatterChart>
        </ResponsiveContainer>
      </div>
    </ChartShell>
  );
}
