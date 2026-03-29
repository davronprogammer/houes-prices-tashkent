import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import ChartShell from "./ChartShell";

const PRICE_COLORS = ["#67e8f9", "#8b5cf6", "#c084fc", "#ec4899", "#f97316"];
const AMENITY_COLORS = ["#8b5cf6", "#67e8f9", "#ec4899", "#34d399"];

function TooltipCard({ active, payload }) {
  if (!active || !payload?.length) return null;
  const item = payload[0];
  return (
    <div className="chart-tooltip">
      <p className="text-sm font-semibold text-white">{item.name}</p>
      <p className="mt-2 text-lg font-semibold text-cyan">{item.value}</p>
    </div>
  );
}

function Donut({ data, colors, innerRadius = 60, outerRadius = 90 }) {
  return (
    <div className="h-[260px]">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="name" innerRadius={innerRadius} outerRadius={outerRadius} paddingAngle={4}>
            {data.map((entry, index) => (
              <Cell key={entry.name} fill={colors[index % colors.length]} />
            ))}
          </Pie>
          <Tooltip content={<TooltipCard />} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

export default function DonutCharts({ priceCategories, amenities }) {
  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <ChartShell title="Price Categories" description="Low, mid, and premium density for the selected view.">
        <Donut data={priceCategories} colors={PRICE_COLORS} />
        <div className="grid gap-2 text-sm text-white/60">
          {priceCategories.map((item) => (
            <div key={item.name} className="flex items-center justify-between rounded-2xl border border-white/8 bg-white/5 px-3 py-2">
              <span>{item.name}</span>
              <span className="text-white">{item.value}</span>
            </div>
          ))}
        </div>
      </ChartShell>

      <ChartShell title="Amenities Distribution" description="Quick signal on convenience features attached to current inventory.">
        <Donut data={amenities} colors={AMENITY_COLORS} />
        <div className="grid gap-2 text-sm text-white/60">
          {amenities.map((item) => (
            <div key={item.name} className="flex items-center justify-between rounded-2xl border border-white/8 bg-white/5 px-3 py-2">
              <span>{item.name}</span>
              <span className="text-white">{item.value}</span>
            </div>
          ))}
        </div>
      </ChartShell>
    </div>
  );
}
