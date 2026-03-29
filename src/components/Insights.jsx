import { motion } from "framer-motion";

export default function Insights({ items }) {
  return (
    <section id="insights" className="grid gap-4 lg:grid-cols-3">
      {items.map((item, index) => (
        <motion.article
          key={item.title}
          initial={{ opacity: 0, y: 18 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.25 }}
          transition={{ duration: 0.45, delay: index * 0.06 }}
          whileHover={{ y: -6 }}
          className="panel-outline glass-panel rounded-[28px] p-5"
        >
          <p className="text-xs uppercase tracking-[0.3em] text-cyan/70">Insight {index + 1}</p>
          <h3 className="mt-4 text-xl font-semibold text-white">{item.title}</h3>
          <p className="mt-3 text-sm leading-7 text-white/62">{item.description}</p>
        </motion.article>
      ))}
    </section>
  );
}
