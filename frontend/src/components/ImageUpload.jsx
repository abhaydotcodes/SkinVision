import { useRef, useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";

function Bracket({ className }) {
  return (
    <svg width="22" height="22" viewBox="0 0 22 22" fill="none" className={className}>
      <path d="M1 8V3a2 2 0 0 1 2-2h5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
    </svg>
  );
}

export default function ImageUpload({ previewUrl, onImageSelected, onAnalyze, onClear, loading }) {
  const inputRef = useRef(null);
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [file, setFile] = useState(null);
  const [dragOver, setDragOver] = useState(false);
  const [cameraActive, setCameraActive] = useState(false);
  const [cameraPermission, setCameraPermission] = useState(null);

  // Start webcam
  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "environment", width: { ideal: 1280 }, height: { ideal: 720 } },
      });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setCameraActive(true);
        setCameraPermission("granted");
      }
    } catch (err) {
      setCameraPermission("denied");
      console.error("Camera access denied:", err);
    }
  };

  // Capture frame from camera
  const capturePhoto = () => {
    if (!videoRef.current || !canvasRef.current) return;

    const context = canvasRef.current.getContext("2d");
    canvasRef.current.width = videoRef.current.videoWidth;
    canvasRef.current.height = videoRef.current.videoHeight;
    context.drawImage(videoRef.current, 0, 0);

    canvasRef.current.toBlob((blob) => {
      const capturedFile = new File([blob], "webcam-capture.jpg", { type: "image/jpeg" });
      handleFile(capturedFile);
      stopCamera();
    }, "image/jpeg", 0.95);
  };

  // Stop webcam
  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      videoRef.current.srcObject.getTracks().forEach((track) => track.stop());
      setCameraActive(false);
    }
  };

  const handleFile = (selectedFile) => {
    if (!selectedFile) return;
    const url = URL.createObjectURL(selectedFile);
    setFile(selectedFile);
    onImageSelected(selectedFile, url);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    handleFile(e.dataTransfer.files?.[0]);
  };

  const handleClear = () => {
    setFile(null);
    stopCamera();
    onClear();
    if (inputRef.current) inputRef.current.value = "";
  };

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (videoRef.current && videoRef.current.srcObject) {
        videoRef.current.srcObject.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  return (
    <div className="glass rounded-2xl p-6 shadow-glass">
      <div className="flex items-center gap-2 mb-5">
        <span className="w-1.5 h-1.5 rounded-full bg-scan shadow-glow" />
        <h2 className="font-display text-xs tracking-[0.2em] uppercase text-mist">Specimen slide</h2>
      </div>

      <AnimatePresence mode="wait">
        {/* CAMERA MODE */}
        {cameraActive && !previewUrl && (
          <motion.div
            key="camera"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="space-y-4"
          >
            <div className="relative rounded-xl overflow-hidden bg-black/40 aspect-video">
              <video
                ref={videoRef}
                autoPlay
                playsInline
                className="w-full h-full object-cover"
              />
              <Bracket className="absolute top-2 left-2 text-line" />
              <Bracket className="absolute top-2 right-2 text-line rotate-90" />
              <Bracket className="absolute bottom-2 right-2 text-line rotate-180" />
              <Bracket className="absolute bottom-2 left-2 text-line -rotate-90" />
            </div>

            <div className="flex gap-3">
              <motion.button
                whileTap={{ scale: 0.98 }}
                onClick={capturePhoto}
                className="flex-1 bg-scan text-ink text-sm font-semibold py-2.5 rounded-lg font-display tracking-wide"
              >
                Capture photo
              </motion.button>
              <button
                onClick={stopCamera}
                className="px-4 py-2.5 text-sm text-mist border border-line rounded-lg hover:text-fog hover:border-mist/40"
              >
                Close camera
              </button>
            </div>
          </motion.div>
        )}

        {/* FILE UPLOAD OR PREVIEW MODE */}
        {!cameraActive && (
          <motion.div
            key="upload"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="perspective"
          >
            {!previewUrl ? (
              <div>
                {/* Upload zone */}
                <div
                  onDragOver={(e) => {
                    e.preventDefault();
                    setDragOver(true);
                  }}
                  onDragLeave={() => setDragOver(false)}
                  onDrop={handleDrop}
                  onClick={() => inputRef.current?.click()}
                  className={`relative h-72 rounded-xl cursor-pointer flex flex-col items-center justify-center text-center border transition-colors duration-300 ${
                    dragOver ? "border-scan/60 bg-scan/[0.04]" : "border-line bg-black/20"
                  }`}
                >
                  <div className="w-10 h-10 rounded-full border border-line flex items-center justify-center mb-4 relative">
                    <div className="w-2 h-2 rounded-full bg-scan/70" />
                  </div>
                  <p className="text-fog text-sm font-medium">Place lesion image on slide</p>
                  <p className="text-mist text-xs mt-1.5 font-mono">JPG · PNG · WEBP — max 10MB</p>
                  <input
                    ref={inputRef}
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    className="hidden"
                    onChange={(e) => handleFile(e.target.files?.[0])}
                  />

                  <Bracket className="absolute top-2 left-2 text-line" />
                  <Bracket className="absolute top-2 right-2 text-line rotate-90" />
                  <Bracket className="absolute bottom-2 right-2 text-line rotate-180" />
                  <Bracket className="absolute bottom-2 left-2 text-line -rotate-90" />
                </div>

                {/* Camera button */}
                <button
                  onClick={startCamera}
                  className="w-full mt-4 text-sm text-mist border border-line rounded-lg hover:text-fog hover:border-mist/40 py-2.5 transition-colors font-mono"
                >
                  📹 or open camera for live capture
                </button>
              </div>
            ) : (
              <div className="relative h-72 rounded-xl overflow-hidden bg-black/30">
                <img src={previewUrl} alt="Specimen preview" className="w-full h-full object-contain" />
                <Bracket className="absolute top-2 left-2 text-line" />
                <Bracket className="absolute top-2 right-2 text-line rotate-90" />
                <Bracket className="absolute bottom-2 right-2 text-line rotate-180" />
                <Bracket className="absolute bottom-2 left-2 text-line -rotate-90" />
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Hidden canvas for camera capture */}
      <canvas ref={canvasRef} className="hidden" />

      {/* Action buttons */}
      {previewUrl && (
        <div className="flex gap-3 mt-5">
          <motion.button
            whileTap={{ scale: 0.98 }}
            onClick={() => onAnalyze(file)}
            disabled={loading}
            className="flex-1 relative bg-scan text-ink text-sm font-semibold py-2.5 rounded-lg disabled:opacity-50 overflow-hidden font-display tracking-wide"
          >
            {loading ? "Scanning…" : "Run analysis"}
          </motion.button>
          <button
            onClick={handleClear}
            disabled={loading}
            className="px-4 py-2.5 text-sm text-mist border border-line rounded-lg hover:text-fog hover:border-mist/40 disabled:opacity-50 transition-colors"
          >
            Clear
          </button>
        </div>
      )}
    </div>
  );
}
