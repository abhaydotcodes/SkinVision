import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Analytics } from "@vercel/analytics/react";
import ImageUpload from "./components/ImageUpload";
import ResultsCard from "./components/ResultsCard";
import NotIdentifiedCard from "./components/NotIdentifiedCard";
import LoadingSpinner from "./components/LoadingSpinner";
import ErrorAlert from "./components/ErrorAlert";
import { useInference } from "./hooks/useInference";

export default function App() {
  const [previewUrl, setPreviewUrl] = useState(null);
  const { predict, loading, error, result, reset } = useInference();

  const handleImageSelected = (file, url) => {
    setPreviewUrl(url);
    reset();
  };

  const handleAnalyze = (file) => predict(file);

  const handleClear = () => {
    setPreviewUrl(null);
    reset();
  };

  return (
    <div className="min-h-screen">
      <Analytics />
      <header className="border-b border-line">
        <div className="max-w-6xl mx-auto px-6 py-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-scan/10 border border-scan/20 flex items-center justify-center">
              <span className="w-2 h-2 rounded-full bg-scan shadow-glow" />
            </div>
            <div>
              <h1 className="font-display text-lg font-semibold text-fog tracking-tight">SkinVision</h1>
              <p className="text-[11px] text-mist font-mono">diagnostic console — chashnit v1</p>
            </div>
          </div>
          <span className="text-[11px] font-mono px-3 py-1.5 rounded-full bg-white/[0.03] text-mist border border-line">
            clinician use only · not a standalone diagnosis
          </span>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-10 grid grid-cols-1 lg:grid-cols-2 gap-8">
        <section>
          <ImageUpload
            previewUrl={previewUrl}
            onImageSelected={handleImageSelected}
            onAnalyze={handleAnalyze}
            onClear={handleClear}
            loading={loading}
          />
        </section>

        <section>
          <AnimatePresence mode="wait">
            {loading && <motion.div key="loading"><LoadingSpinner /></motion.div>}
            {!loading && error && <motion.div key="error"><ErrorAlert error={error} /></motion.div>}
            {!loading && !error && result?.status === "success" && (
              <motion.div key="success"><ResultsCard result={result} /></motion.div>
            )}
            {!loading && !error && result?.status === "not_identified" && (
              <motion.div key="not-identified"><NotIdentifiedCard /></motion.div>
            )}
            {!loading && !error && !result && (
              <motion.div
                key="empty"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="glass rounded-2xl h-full flex flex-col items-center justify-center text-center p-12 border-dashed"
              >
                <div className="font-mono text-mist text-xs space-y-1.5">
                  <p className="text-scan/70">&gt; awaiting specimen</p>
                  <p>place an image on the slide, then run analysis</p>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </section>
      </main>

      <footer className="max-w-6xl mx-auto px-6 py-8 text-xs text-mist font-mono">
        images are processed in memory and discarded — nothing is stored. results require dermatologist review before reaching a patient.
      </footer>
    </div>
  );
}
