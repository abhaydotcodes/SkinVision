import { motion } from "framer-motion";

export default function ErrorAlert({ error }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-2xl p-6 shadow-glass border-alert/20"
    >
      <div className="flex items-center gap-2 mb-1.5">
        <span className="w-1.5 h-1.5 rounded-full bg-alert" />
        <p className="text-alert text-xs font-display tracking-[0.15em] uppercase">Analysis failed</p>
      </div>
      <p className="text-fog/80 text-sm font-mono">{error}</p>
    </motion.div>
  );
}
