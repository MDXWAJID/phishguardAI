module.exports = {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        bgDark: "#0a0e1a",
        panelBg: "#101828",
        borderLow: "rgba(0, 255, 255, 0.1)", // cyan low opacity
        accentCyan: "#00e5ff",
        accentGreen: "#00ff9d",
        accentAmber: "#ffbf00",
        accentRed: "#ff4d4f"
      },
      borderWidth: {
        thin: "1px"
      },
      borderRadius: {
        lg: "0.5rem"
      },
      boxShadow: {
        glow: "0 0 8px rgba(0, 255, 255, 0.4)"
      }
    }
  },
  plugins: []
};
