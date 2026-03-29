import { motion } from "framer-motion";
import { BarChart3, Sparkles } from "lucide-react";
import { NAV_ITEMS } from "../lib/constants";

export default function Navbar() {
  return (
    <motion.header
      initial={{ opacity: 0, y: -18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="sticky top-0 z-50 border-b border-white/10 bg-[#07030f]/70 backdrop-blur-xl"
    >
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        <a href="#dashboard" className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-white/5 shadow-glow">
            <BarChart3 className="h-5 w-5 text-cyan" />
          </div>
          <div>
            <p className="font-display text-sm uppercase tracking-[0.35em] text-white/45">Tashkent</p>
            <p className="font-display text-lg font-semibold text-white">House Analytics</p>
          </div>
        </a>

        <nav className="hidden items-center gap-2 rounded-full border border-white/10 bg-white/5 p-1 md:flex">
          {NAV_ITEMS.map((item) => (
            <a
              key={item.id}
              href={`#${item.id}`}
              className="rounded-full px-4 py-2 text-sm text-white/72 transition duration-300 hover:bg-white/10 hover:text-white"
            >
              {item.label}
            </a>
          ))}
        </nav>

        <div className="hidden items-center gap-2 rounded-full border border-fuchsia-400/20 bg-fuchsia-500/10 px-3 py-2 text-xs text-fuchsia-100 sm:flex">
          <Sparkles className="h-4 w-4 text-fuchsia-300" />
          Live market intelligence
        </div>
      </div>
    </motion.header>
  );
}
