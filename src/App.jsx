import { lazy, Suspense, startTransition, useDeferredValue, useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Activity, Database, Radar } from "lucide-react";
import Navbar from "./components/Navbar";
import KPISection from "./components/KPISection";
import Filters from "./components/Filters";
import SectionHeading from "./components/SectionHeading";
import SkeletonDashboard from "./components/SkeletonDashboard";
import Insights from "./components/Insights";
import { useDashboardData } from "./hooks/useDashboardData";
import {
  buildAmenitiesData,
  buildDistrictPriceData,
  buildDistributionData,
  buildHeatmapData,
  buildMapPoints,
  buildPriceCategoryData,
  buildScatterData,
  buildYearlyTrendData,
  computeKpis,
  filterRows,
  generateInsights,
} from "./lib/data-utils";
import { formatCurrency, formatNumber } from "./lib/formatters";

const DistrictBarChart = lazy(() => import("./components/Charts/DistrictBarChart"));
const YearlyTrendChart = lazy(() => import("./components/Charts/YearlyTrendChart"));
const PriceDistributionChart = lazy(() => import("./components/Charts/PriceDistributionChart"));
const RoomsScatterChart = lazy(() => import("./components/Charts/RoomsScatterChart"));
const HeatmapSection = lazy(() => import("./components/Charts/HeatmapSection"));
const DonutCharts = lazy(() => import("./components/Charts/DonutCharts"));
const Map = lazy(() => import("./components/Map"));
const Table = lazy(() => import("./components/Table"));

function DashboardFallback() {
  return <div className="glass-panel h-[320px] rounded-[28px] border border-white/8 bg-white/5" />;
}

export default function App() {
  const { rows, domain, loading, error } = useDashboardData();
  const [sortOrder, setSortOrder] = useState("desc");
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [filters, setFilters] = useState(null);
  const deferredSearch = useDeferredValue(search);

  useEffect(() => {
    if (domain && !filters) {
      setFilters({
        districts: [],
        rooms: [],
        years: [],
        priceRange: domain.priceRange,
        areaRange: domain.areaRange,
      });
    }
  }, [domain, filters]);

  const filteredRows = useMemo(() => {
    if (!rows.length || !filters) return [];
    const narrowed = filterRows(rows, filters);
    if (!deferredSearch.trim()) return narrowed;

    const query = deferredSearch.toLowerCase();
    return narrowed.filter(
      (item) =>
        item.district.toLowerCase().includes(query) ||
        item.condition.toLowerCase().includes(query),
    );
  }, [deferredSearch, filters, rows]);

  const kpis = useMemo(() => computeKpis(filteredRows), [filteredRows]);
  const districtPrices = useMemo(() => buildDistrictPriceData(filteredRows, sortOrder), [filteredRows, sortOrder]);
  const yearlyTrend = useMemo(() => buildYearlyTrendData(filteredRows), [filteredRows]);
  const distribution = useMemo(() => buildDistributionData(filteredRows), [filteredRows]);
  const scatter = useMemo(() => buildScatterData(filteredRows), [filteredRows]);
  const heatmap = useMemo(() => buildHeatmapData(filteredRows), [filteredRows]);
  const priceCategories = useMemo(() => buildPriceCategoryData(filteredRows), [filteredRows]);
  const amenities = useMemo(() => buildAmenitiesData(filteredRows), [filteredRows]);
  const mapPoints = useMemo(() => buildMapPoints(filteredRows), [filteredRows]);
  const insights = useMemo(() => generateInsights(filteredRows, kpis), [filteredRows, kpis]);

  useEffect(() => {
    setPage(1);
  }, [deferredSearch, filters]);

  if (loading || !filters || !domain) {
    return (
      <div className="min-h-screen bg-obsidian px-4 py-10 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          <SkeletonDashboard />
        </div>
      </div>
    );
  }

  if (error) {
    return <div className="flex min-h-screen items-center justify-center text-white">{error}</div>;
  }

  function updateFilter(key, value) {
    startTransition(() => {
      setFilters((current) => ({ ...current, [key]: value }));
    });
  }

  function toggleInList(list, value) {
    return list.includes(value) ? list.filter((item) => item !== value) : [...list, value];
  }

  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="pointer-events-none absolute inset-0 opacity-30">
        <div className="absolute left-0 top-0 h-64 w-64 rounded-full bg-violet-500/30 blur-3xl" />
        <div className="absolute right-0 top-24 h-72 w-72 rounded-full bg-cyan-400/20 blur-3xl" />
        <div className="absolute bottom-0 left-1/3 h-80 w-80 rounded-full bg-fuchsia-500/20 blur-3xl" />
      </div>

      <Navbar />

      <main className="relative mx-auto flex max-w-7xl flex-col gap-12 px-4 py-8 sm:px-6 lg:px-8">
        <section id="dashboard" className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_320px] lg:items-end">
          <motion.div
            initial={{ opacity: 0, y: 28 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.55 }}
            className="max-w-4xl"
          >
            <p className="mb-4 text-xs uppercase tracking-[0.4em] text-cyan/80">Premium analytics workspace</p>
            <h1 className="font-display text-5xl font-semibold leading-[0.95] tracking-tight text-white sm:text-6xl lg:text-7xl">
              Tashkent <span className="text-gradient">House Prices Dashboard</span>
            </h1>
            <p className="mt-6 max-w-2xl text-base leading-8 text-white/64 sm:text-lg">
              A high-contrast SaaS-style command center for district pricing, yearly momentum, inventory quality, and affordability shifts across Tashkent.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.55, delay: 0.08 }}
            className="panel-outline glass-panel rounded-[32px] p-5"
          >
            <div className="grid gap-5">
              <div className="flex items-center gap-3">
                <div className="rounded-2xl border border-white/10 bg-white/5 p-3">
                  <Activity className="h-5 w-5 text-cyan" />
                </div>
                <div>
                  <p className="text-xs uppercase tracking-[0.25em] text-white/42">Live filters</p>
                  <p className="text-sm text-white/72">Real-time updates without reloads</p>
                </div>
              </div>
              <div className="grid gap-3">
                <div className="rounded-2xl border border-white/8 bg-white/5 p-4">
                  <p className="text-sm text-white/52">Selected inventory</p>
                  <p className="mt-2 text-3xl font-semibold text-white">{formatNumber(filteredRows.length)}</p>
                </div>
                <div className="rounded-2xl border border-white/8 bg-white/5 p-4">
                  <p className="text-sm text-white/52">Average rent</p>
                  <p className="mt-2 text-3xl font-semibold text-cyan">{formatCurrency(kpis.averagePrice)}</p>
                </div>
              </div>
            </div>
          </motion.div>
        </section>

        <KPISection kpis={kpis} totalListings={filteredRows.length} />

        <section className="grid gap-4 lg:grid-cols-[320px_minmax(0,1fr)]">
          <Filters
            domain={domain}
            filters={filters}
            search={search}
            onSearchChange={setSearch}
            onToggleDistrict={(district) => updateFilter("districts", toggleInList(filters.districts, district))}
            onToggleRoom={(room) => updateFilter("rooms", toggleInList(filters.rooms, room))}
            onToggleYear={(year) => updateFilter("years", toggleInList(filters.years, year))}
            onPriceRangeChange={(value) => updateFilter("priceRange", value)}
            onAreaRangeChange={(value) => updateFilter("areaRange", value)}
            onReset={() =>
              setFilters({
                districts: [],
                rooms: [],
                years: [],
                priceRange: domain.priceRange,
                areaRange: domain.areaRange,
              })
            }
          />

          <div className="grid gap-4">
            <Suspense fallback={<DashboardFallback />}>
              <DistrictBarChart data={districtPrices} sortOrder={sortOrder} onSortChange={setSortOrder} />
            </Suspense>
            <div className="grid gap-4 xl:grid-cols-2">
              <Suspense fallback={<DashboardFallback />}>
                <YearlyTrendChart
                  data={yearlyTrend}
                  roomFilterLabel={filters.rooms.length ? `${filters.rooms.join(", ")} rooms` : ""}
                />
              </Suspense>
              <Suspense fallback={<DashboardFallback />}>
                <PriceDistributionChart data={distribution} />
              </Suspense>
            </div>
            <Suspense fallback={<DashboardFallback />}>
              <RoomsScatterChart data={scatter} />
            </Suspense>
          </div>
        </section>

        <SectionHeading
          eyebrow="Pattern matrix"
          title="Temporal and geographic pressure zones"
          description="Use the heatmap and donut breakdowns to read where demand clusters, how inventory quality shifts, and which segments are dominating the current slice."
        />

        <div className="grid gap-4">
          <Suspense fallback={<DashboardFallback />}>
            <HeatmapSection data={heatmap} />
          </Suspense>
          <Suspense fallback={<DashboardFallback />}>
            <DonutCharts priceCategories={priceCategories} amenities={amenities} />
          </Suspense>
        </div>

        <SectionHeading
          eyebrow="Spatial read"
          title="District footprint"
          description="A stylized geo layer gives the dashboard a spatial anchor even when listing-level coordinates are unavailable."
        />

        <Suspense fallback={<DashboardFallback />}>
          <Map points={mapPoints} />
        </Suspense>

        <SectionHeading
          eyebrow="Auto insights"
          title="Generated takeaways"
          description="Short synthesized observations generated directly from the active filters and current market shape."
        />

        <Insights items={insights} />

        <Suspense fallback={<DashboardFallback />}>
          <Table rows={filteredRows} page={page} onPageChange={setPage} search={search} />
        </Suspense>

        <section id="about" className="panel-outline glass-panel rounded-[32px] p-6 sm:p-8">
          <div className="grid gap-8 lg:grid-cols-[1.2fr_0.8fr]">
            <div>
              <SectionHeading
                eyebrow="About the data"
                title="Built on your Tashkent rental pipeline"
                description="This frontend reads the processed CSV output and turns it into a responsive analytics workspace. The dataset includes district, price, rooms, area, year, amenities, and condition features derived from your data pipeline."
              />
            </div>
            <div className="grid gap-3">
              <div className="rounded-[24px] border border-white/10 bg-white/5 p-4">
                <div className="flex items-center gap-3">
                  <Database className="h-5 w-5 text-cyan" />
                  <p className="font-medium text-white">Data shape</p>
                </div>
                <p className="mt-3 text-sm leading-7 text-white/58">
                  District, price, rooms, area, seasonality, encoded features, and amenity scoring are available from the final dataset.
                </p>
              </div>
              <div className="rounded-[24px] border border-white/10 bg-white/5 p-4">
                <div className="flex items-center gap-3">
                  <Radar className="h-5 w-5 text-fuchsia-300" />
                  <p className="font-medium text-white">UX profile</p>
                </div>
                <p className="mt-3 text-sm leading-7 text-white/58">
                  Built with React, Vite, Tailwind CSS, Framer Motion, and Recharts with responsive layouts and lazy-loaded dashboard modules.
                </p>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
