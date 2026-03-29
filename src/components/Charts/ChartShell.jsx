import { motion } from "framer-motion";

export default function ChartShell({ title, description, action, children, className = "" }) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.25 }}
      transition={{ duration: 0.45 }}
      className={`panel-outline glass-panel rounded-[30px] p-5 lg:p-6 ${className}`}
    >
      <div className="mb-5 flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="text-xl font-semibold text-white">{title}</h3>
          {description ? <p className="mt-2 max-w-2xl text-sm leading-6 text-white/58">{description}</p> : null}
        </div>
        {action}
      </div>
      {children}
    </motion.section>
  );
}
