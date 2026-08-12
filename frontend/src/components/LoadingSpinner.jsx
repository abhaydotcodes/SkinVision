import { motion } from "framer-motion";

export default function LoadingSpinner() {
  return (
    <div className="glass rounded-2xl p-12 flex flex-col items-center justify-center h-full shadow-glass">
      <div className="relative w-16 h-16 perspective">
        <motion.div
          className="absolute inset-0 rounded-full border border-scan/30"
          animate={{ rotateX: 360, rotateY: 180 }}
          transition={{ duration: 3, repeat: Infinity, ease: "linear" }}
          style={{ transformStyle: "preserve-3d" }}
        />
        <motion.div
          className="absolute inset-2 rounded-full border-t-2 border-scan"
          animate={{ rotate: 360 }}
          transition={{ duration: 1.1, repeat: Infinity, ease: "linear" }}
        />
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="w-1.5 h-1.5 rounded-full bg-scan shadow-glow" />
        </div>
      </div>

      <p className="font-mono text-xs text-scan mt-6 tracking-wide">running inference…</p>
      <div className="flex flex-col gap-1.5 mt-3 text-center">
        <StatusLine label="feature extraction" delay={0} />
        <StatusLine label="grad-cam attention map" delay={0.6} />
        <StatusLine label="lime explanation" delay={1.2} />
      </div>
    </div>
  );
}

function StatusLine({ label, delay }) {
  return (
    <motion.p
      initial={{ opacity: 0.3 }}
      animate={{ opacity: [0.3, 1, 0.3] }}
      transition={{ duration: 1.8, repeat: Infinity, delay, ease: "easeInOut" }}
      className="font-mono text-[11px] text-mist"
    >
      {label}
    </motion.p>
  );
}
