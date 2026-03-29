import { motion } from "framer-motion";
import { Home, Landmark, Sparkles, TrendingUp } from "lucide-react";
import AnimatedCounter from "./AnimatedCounter";
import { formatCurrency, formatNumber } from "../lib/formatters";

const KPI_ICONS = [TrendingUp, Landmark, Home, Sparkles];

export default function KPISection({ kpis, totalListings }) {
  const items = [
    {
      label: "Average Price",
      value: kpis.averagePrice,
      formatter: (value) => formatCurrency(value),
      accent: "from-violet-500/35 to-fuchsia-500/10",
      note: `${formatNumber(totalListings)} active listings in the filtered view`,
    },
    {
      label: "Median Price",
      value: kpis.medianPrice,
      formatter: (value) => formatCurrency(value),
      accent: "from-cyan-500/30 to-blue-500/10",
      note: "Balanced against outliers and premium spikes",
    },
    {
      label: "Most Expensive District",
      value: kpis.expensiveDistrict,
      formatter: (value) => value,
      accent: "from-fuchsia-500/25 to-purple-500/10",
      note: "Current premium zone in the selected slice",
    },
    {
      label: "Cheapest District",
      value: kpis.cheapestDistrict,
      formatter: (value) => value,
      accent: "from-emerald-500/25 to-cyan-500/10",
      note: "Strongest affordability signal right now",
    },
  ];

  return (
    <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
      {items.map((item, index) => {
        const Icon = KPI_ICONS[index];
        return (
          <motion.article
            key={item.label}
            initial={{ opacity: 0, y: 22 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.4 }}
            transition={{ duration: 0.45, delay: index * 0.08 }}
            whileHover={{ y: -6, scale: 1.01 }}
            className="panel-outline glass-panel group relative overflow-hidden rounded-[28px] p-5"
          >
            <div className={`absolute inset-0 bg-gradient-to-br ${item.accent} opacity-80 transition duration-500 group-hover:opacity-100`} />
            <div className="relative">
              <div className="mb-8 flex items-center justify-between">
                <span className="text-sm text-white/58">{item.label}</span>
                <div className="rounded-2xl border border-white/10 bg-white/5 p-3">
                  <Icon className="h-4 w-4 text-white" />
                </div>
              </div>
              <div className="font-display text-3xl font-semibold text-white sm:text-[2rem]">
                {typeof item.value === "number" ? (
                  <AnimatedCounter value={item.value} formatter={item.formatter} />
                ) : (
                  item.value
                )}
              </div>
              <p className="mt-3 text-sm leading-6 text-white/64">{item.note}</p>
            </div>
          </motion.article>
        );
      })}
    </section>
  );
}
