import { motion } from "framer-motion";
import ChartShell from "./ChartShell";
import { formatCurrency } from "../../lib/formatters";

function colorForValue(value, min, max) {
  if (max === min) return "rgba(139,92,246,0.5)";
  const ratio = (value - min) / (max - min);
  const violet = 120 + ratio * 80;
  return `rgba(${violet}, ${90 + ratio * 60}, ${220 - ratio * 70}, ${0.22 + ratio * 0.7})`;
}

export default function HeatmapSection({ data }) {
  const districts = [...new Set(data.map((item) => item.district))];
  const years = [...new Set(data.map((item) => item.year))];
  const values = data.map((item) => item.averagePrice);
  const min = Math.min(...values);
  const max = Math.max(...values);

  return (
    <ChartShell
      title="District vs Year Heatmap"
      description="Color intensity reveals where price pressure compounds across time and location."
    >
      <div className="overflow-x-auto">
        <div className="grid min-w-[640px] gap-2" style={{ gridTemplateColumns: `180px repeat(${years.length}, minmax(70px, 1fr))` }}>
          <div />
          {years.map((year) => (
            <div key={year} className="pb-2 text-center text-xs uppercase tracking-[0.2em] text-white/45">
              {year}
            </div>
          ))}
          {districts.map((district) => (
            <div key={district} className="contents">
              <div className="flex items-center pr-3 text-sm text-white/64">{district}</div>
              {years.map((year) => {
                const cell = data.find((item) => item.district === district && item.year === year);
                const value = cell?.averagePrice ?? 0;
                return (
                  <motion.div
                    key={`${district}-${year}`}
                    whileHover={{ scale: 1.05 }}
                    className="group relative flex aspect-square items-center justify-center rounded-2xl border border-white/8 text-sm text-white transition"
                    style={{ background: colorForValue(value, min, max) }}
                  >
                    {value ? value : "-"}
                    <div className="pointer-events-none absolute bottom-full left-1/2 z-10 mb-2 hidden w-max -translate-x-1/2 rounded-2xl border border-white/10 bg-[#0b0616]/95 px-3 py-2 text-left text-xs text-white shadow-2xl group-hover:block">
                      <p className="font-semibold">{district}</p>
                      <p className="text-white/55">{year}</p>
                      <p className="mt-1 text-cyan">{formatCurrency(value)}</p>
                    </div>
                  </motion.div>
                );
              })}
            </div>
          ))}
        </div>
      </div>
    </ChartShell>
  );
}
