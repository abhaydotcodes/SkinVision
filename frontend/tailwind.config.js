export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#060B14",       // background
        panel: "#0C1524",     // raised surface base
        line: "#1B2536",      // hairline borders
        scan: "#22D3C0",      // primary accent — dermatoscope teal
        signal: "#F5B544",    // confidence amber
        alert: "#FF6B6B",     // reserved: errors / not-identified only
        mist: "#8B98A9",      // muted text
        fog: "#E6EDF3",       // primary text
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'IBM Plex Sans'", "sans-serif"],
        mono: ["'IBM Plex Mono'", "monospace"],
      },
      boxShadow: {
        glass: "0 8px 32px rgba(0,0,0,0.35)",
        glow: "0 0 24px rgba(34,211,192,0.25)",
      },
    },
  },
  plugins: [],
};
