import { motion } from "framer-motion";
import { MapPinned } from "lucide-react";
import { formatCurrency } from "../lib/formatters";

export default function Map({ points }) {
  return (
    <section className="panel-outline glass-panel rounded-[30px] p-5 lg:p-6">
      <div className="mb-5 flex items-center gap-3">
        <div className="rounded-2xl border border-white/10 bg-white/5 p-3">
          <MapPinned className="h-5 w-5 text-cyan" />
        </div>
        <div>
          <h3 className="text-xl font-semibold text-white">District Geo View</h3>
          <p className="mt-1 text-sm text-white/58">
            Stylized district map using centroid positions. Bubble size reflects listing volume.
          </p>
        </div>
      </div>

      <div className="relative overflow-hidden rounded-[28px] border border-white/10 bg-[radial-gradient(circle_at_top,rgba(139,92,246,0.16),transparent_35%),linear-gradient(180deg,#140c24,#090510)]">
        <div className="absolute inset-0 bg-grid bg-[size:42px_42px] opacity-20" />
        <div className="relative h-[360px]">
          {points.map((point, index) => (
            <motion.div
              key={point.district}
              initial={{ opacity: 0, scale: 0.4 }}
              whileInView={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.35, delay: index * 0.04 }}
              whileHover={{ scale: 1.08 }}
              className="group absolute"
              style={{ left: `${point.x}%`, top: `${point.y}%` }}
            >
              <div
                className="relative flex -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full border border-cyan/30 bg-cyan/15 text-xs font-semibold text-white shadow-[0_0_40px_rgba(103,232,249,0.18)]"
                style={{
                  width: `${52 + point.listings * 0.12}px`,
                  height: `${52 + point.listings * 0.12}px`,
                }}
              >
                {point.district.slice(0, 3).toUpperCase()}
              </div>
              <div className="pointer-events-none absolute left-1/2 top-full z-10 mt-3 hidden w-44 -translate-x-1/2 rounded-2xl border border-white/10 bg-[#0b0616]/95 p-3 text-left text-xs text-white shadow-2xl group-hover:block">
                <p className="font-semibold">{point.district}</p>
                <p className="mt-1 text-cyan">{formatCurrency(point.averagePrice)}</p>
                <p className="mt-1 text-white/55">{point.listings} listings</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
