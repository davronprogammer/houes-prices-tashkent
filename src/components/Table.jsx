import { motion } from "framer-motion";
import { ChevronLeft, ChevronRight, Download } from "lucide-react";
import { formatCurrency, formatNumber } from "../lib/formatters";

const PAGE_SIZE = 8;

function exportToCsv(rows) {
  const headers = ["district", "price", "rooms", "area", "year", "condition", "amenities"];
  const csv = [
    headers.join(","),
    ...rows.map((row) => headers.map((key) => JSON.stringify(row[key] ?? "")).join(",")),
  ].join("\n");

  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "tashkent-dashboard-export.csv";
  link.click();
  URL.revokeObjectURL(url);
}

export default function Table({ rows, page, onPageChange, search }) {
  const totalPages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  const currentPage = Math.min(page, totalPages);
  const start = (currentPage - 1) * PAGE_SIZE;
  const paginatedRows = rows.slice(start, start + PAGE_SIZE);

  return (
    <motion.section
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.15 }}
      transition={{ duration: 0.45 }}
      className="panel-outline glass-panel rounded-[30px] p-5 lg:p-6"
    >
      <div className="mb-5 flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="text-xl font-semibold text-white">Table View</h3>
          <p className="mt-2 text-sm text-white/58">
            Search-aware listings table with pagination and CSV export.
            {search ? ` Searching for "${search}".` : ""}
          </p>
        </div>
        <button
          type="button"
          onClick={() => exportToCsv(rows)}
          className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-2 text-sm text-white/72 transition hover:bg-white/10 hover:text-white"
        >
          <Download className="h-4 w-4" />
          Export CSV
        </button>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full border-separate border-spacing-y-2 text-sm">
          <thead>
            <tr className="text-left text-white/44">
              <th className="pb-2 font-medium">District</th>
              <th className="pb-2 font-medium">Price</th>
              <th className="pb-2 font-medium">Rooms</th>
              <th className="pb-2 font-medium">Area</th>
              <th className="pb-2 font-medium">Year</th>
              <th className="pb-2 font-medium">Condition</th>
              <th className="pb-2 font-medium">Amenities</th>
            </tr>
          </thead>
          <tbody>
            {paginatedRows.map((row) => (
              <tr key={`${row.id}-${row.district}-${row.price}`} className="rounded-2xl bg-white/[0.04] text-white/80">
                <td className="rounded-l-2xl px-4 py-4 font-medium text-white">{row.district}</td>
                <td className="px-4 py-4 text-cyan">{formatCurrency(row.price)}</td>
                <td className="px-4 py-4">{row.rooms}</td>
                <td className="px-4 py-4">{formatNumber(row.area)} m²</td>
                <td className="px-4 py-4">{row.year}</td>
                <td className="px-4 py-4">{row.condition}</td>
                <td className="rounded-r-2xl px-4 py-4">{row.amenities}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-5 flex items-center justify-between">
        <p className="text-sm text-white/50">
          Page {currentPage} of {totalPages}
        </p>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => onPageChange(Math.max(1, currentPage - 1))}
            disabled={currentPage === 1}
            className="rounded-full border border-white/10 bg-white/5 p-2 text-white/70 transition disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={() => onPageChange(Math.min(totalPages, currentPage + 1))}
            disabled={currentPage === totalPages}
            className="rounded-full border border-white/10 bg-white/5 p-2 text-white/70 transition disabled:opacity-40"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      </div>
    </motion.section>
  );
}
