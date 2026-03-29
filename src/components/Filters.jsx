import { motion } from "framer-motion";
import { RotateCcw, Search, SlidersHorizontal } from "lucide-react";

function FilterChip({ active, label, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-full border px-3 py-2 text-sm transition duration-300 ${
        active
          ? "border-cyan/40 bg-cyan/15 text-cyan"
          : "border-white/10 bg-white/5 text-white/64 hover:border-white/20 hover:bg-white/10 hover:text-white"
      }`}
    >
      {label}
    </button>
  );
}

export default function Filters({
  domain,
  filters,
  search,
  onSearchChange,
  onToggleDistrict,
  onToggleRoom,
  onToggleYear,
  onPriceRangeChange,
  onAreaRangeChange,
  onReset,
}) {
  return (
    <motion.aside
      initial={{ opacity: 0, x: -18 }}
      whileInView={{ opacity: 1, x: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      transition={{ duration: 0.45 }}
      className="panel-outline glass-panel rounded-[30px] p-5 lg:p-6"
    >
      <div className="mb-5 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-white/40">Control Center</p>
          <h3 className="mt-2 flex items-center gap-2 text-xl font-semibold text-white">
            <SlidersHorizontal className="h-5 w-5 text-cyan" />
            Filters
          </h3>
        </div>
        <button
          type="button"
          onClick={onReset}
          className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-2 text-sm text-white/72 transition hover:bg-white/10 hover:text-white"
        >
          <RotateCcw className="h-4 w-4" />
          Reset
        </button>
      </div>

      <label className="mb-6 block">
        <span className="mb-2 block text-sm text-white/60">Search district or condition</span>
        <div className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/5 px-4 py-3">
          <Search className="h-4 w-4 text-white/40" />
          <input
            value={search}
            onChange={(event) => onSearchChange(event.target.value)}
            placeholder="Search..."
            className="w-full bg-transparent text-sm text-white outline-none placeholder:text-white/30"
          />
        </div>
      </label>

      <div className="space-y-6">
        <section>
          <h4 className="mb-3 text-sm text-white/58">Districts</h4>
          <div className="flex flex-wrap gap-2">
            {domain.districts.map((district) => (
              <FilterChip
                key={district}
                label={district}
                active={filters.districts.includes(district)}
                onClick={() => onToggleDistrict(district)}
              />
            ))}
          </div>
        </section>

        <section>
          <h4 className="mb-3 text-sm text-white/58">Rooms</h4>
          <div className="flex flex-wrap gap-2">
            {domain.roomOptions.map((room) => (
              <FilterChip
                key={room}
                label={`${room} room`}
                active={filters.rooms.includes(room)}
                onClick={() => onToggleRoom(room)}
              />
            ))}
          </div>
        </section>

        <section>
          <h4 className="mb-3 text-sm text-white/58">Years</h4>
          <div className="flex flex-wrap gap-2">
            {domain.years.map((year) => (
              <FilterChip
                key={year}
                label={year}
                active={filters.years.includes(year)}
                onClick={() => onToggleYear(year)}
              />
            ))}
          </div>
        </section>

        <section className="grid gap-4 md:grid-cols-2 lg:grid-cols-1">
          <div>
            <div className="mb-3 flex items-center justify-between text-sm text-white/58">
              <span>Price range</span>
              <span>${filters.priceRange[0]} - ${filters.priceRange[1]}</span>
            </div>
            <div className="grid gap-3">
              <input
                type="range"
                min={domain.priceRange[0]}
                max={domain.priceRange[1]}
                value={filters.priceRange[0]}
                onChange={(event) =>
                  onPriceRangeChange([Math.min(Number(event.target.value), filters.priceRange[1] - 25), filters.priceRange[1]])
                }
                className="accent-violet-400"
              />
              <input
                type="range"
                min={domain.priceRange[0]}
                max={domain.priceRange[1]}
                value={filters.priceRange[1]}
                onChange={(event) =>
                  onPriceRangeChange([filters.priceRange[0], Math.max(Number(event.target.value), filters.priceRange[0] + 25)])
                }
                className="accent-cyan"
              />
            </div>
          </div>

          <div>
            <div className="mb-3 flex items-center justify-between text-sm text-white/58">
              <span>Area range</span>
              <span>{filters.areaRange[0]} - {filters.areaRange[1]} m²</span>
            </div>
            <div className="grid gap-3">
              <input
                type="range"
                min={domain.areaRange[0]}
                max={domain.areaRange[1]}
                value={filters.areaRange[0]}
                onChange={(event) =>
                  onAreaRangeChange([Math.min(Number(event.target.value), filters.areaRange[1] - 1), filters.areaRange[1]])
                }
                className="accent-violet-400"
              />
              <input
                type="range"
                min={domain.areaRange[0]}
                max={domain.areaRange[1]}
                value={filters.areaRange[1]}
                onChange={(event) =>
                  onAreaRangeChange([filters.areaRange[0], Math.max(Number(event.target.value), filters.areaRange[0] + 1)])
                }
                className="accent-cyan"
              />
            </div>
          </div>
        </section>
      </div>
    </motion.aside>
  );
}
