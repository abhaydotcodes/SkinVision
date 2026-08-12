import { motion } from "framer-motion";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.08, delayChildren: 0.05 } },
};
const item = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.4, ease: [0.16, 1, 0.3, 1] } },
};

export default function ResultsCard({ result }) {
  const { predictions, overall_confidence, gradcam_heatmap, lime_explanation, lime_overlay } = result;
  const confidencePct = (overall_confidence * 100).toFixed(1);

  return (
    <motion.div
      variants={container}
      initial="hidden"
      animate="show"
      className="glass rounded-2xl p-6 shadow-glass space-y-7"
    >
      <motion.div variants={item} className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="w-1.5 h-1.5 rounded-full bg-scan shadow-glow" />
          <h2 className="font-display text-xs tracking-[0.2em] uppercase text-mist">Diagnostic readout</h2>
        </div>
        <span className="font-mono text-xs px-2.5 py-1 rounded-full bg-scan/10 text-scan border border-scan/20">
          {confidencePct}% confidence
        </span>
      </motion.div>

      <motion.div variants={item} className="space-y-4">
        {predictions.map((p) => (
          <div key={p.rank}>
            <div className="flex justify-between items-baseline mb-1.5">
              <span className="text-sm text-fog">
                <span className="font-mono text-mist mr-2">0{p.rank}</span>
                {p.disease}
              </span>
              <span className="font-mono text-xs text-mist">{p.accuracy_score}%</span>
            </div>
            <div className="h-1 bg-white/5 rounded-full overflow-hidden">
              <motion.div
                className={`h-full rounded-full ${p.rank === 1 ? "bg-scan" : "bg-mist/40"}`}
                initial={{ width: 0 }}
                animate={{ width: `${p.accuracy_score}%` }}
                transition={{ duration: 0.8, delay: 0.15 * p.rank, ease: [0.16, 1, 0.3, 1] }}
              />
            </div>
          </div>
        ))}
      </motion.div>

      {gradcam_heatmap && (
        <motion.div variants={item}>
          <h3 className="font-display text-xs tracking-[0.15em] uppercase text-mist mb-2.5">Grad-CAM attention</h3>
          <div className="rounded-xl overflow-hidden border border-line">
            <img src={gradcam_heatmap} alt="Grad-CAM heatmap" className="w-full" />
          </div>
          <p className="text-xs text-mist mt-2">Warmer regions indicate higher model attention.</p>
        </motion.div>
      )}

      {lime_overlay && (
        <motion.div variants={item}>
          <h3 className="font-display text-xs tracking-[0.15em] uppercase text-mist mb-2.5">LIME regions</h3>
          <div className="rounded-xl overflow-hidden border border-line">
            <img src={lime_overlay} alt="LIME overlay" className="w-full" />
          </div>
        </motion.div>
      )}

      {lime_explanation && (
        <motion.div variants={item} className="glass rounded-xl p-4 border-scan/10">
          <h3 className="font-display text-xs tracking-[0.15em] uppercase text-mist mb-1.5">Reasoning</h3>
          <p className="text-sm text-fog/90 leading-relaxed">{lime_explanation}</p>
        </motion.div>
      )}

      <motion.div variants={item} className="flex gap-3 pt-2 border-t border-line">
        <button className="flex-1 bg-fog text-ink text-sm font-semibold py-2.5 rounded-lg hover:bg-white transition-colors font-display tracking-wide">
          Approve & finalize
        </button>
        <button className="px-4 py-2.5 text-sm text-mist border border-line rounded-lg hover:text-fog hover:border-mist/40 transition-colors">
          Flag for review
        </button>
      </motion.div>
    </motion.div>
  );
}
