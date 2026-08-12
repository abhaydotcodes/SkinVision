import { motion } from "framer-motion";

export default function NotIdentifiedCard() {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.97 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
      className="glass rounded-2xl p-12 flex flex-col items-center justify-center text-center h-full shadow-glass"
    >
      <div className="relative w-14 h-14 mb-5">
        <div className="absolute inset-0 rounded-full border border-line" />
        <motion.div
          className="absolute inset-0 rounded-full border border-mist/30"
          animate={{ scale: [1, 1.6], opacity: [0.5, 0] }}
          transition={{ duration: 2, repeat: Infinity, ease: "easeOut" }}
        />
        <div className="absolute inset-0 flex items-center justify-center font-mono text-mist text-lg">
          —
        </div>
      </div>
      <p className="text-fog font-medium">Skin disease not identified.</p>
      <p className="text-mist text-xs mt-2 max-w-[220px] font-mono leading-relaxed">
        no confident match against the 23 trained classes
      </p>
    </motion.div>
  );
}
