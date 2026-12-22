import type { NextConfig } from "next";

const config: NextConfig = {
  devIndicators: false,
  async rewrites() {
    // Use the same browser cookie for both weekly totals and routines.
    return [
      {
        source: "/api/progress/weekly",
        destination: "http://127.0.0.1:8000/api/progress/weekly",
      },
      {
        source: "/api/plans",
        destination: "http://127.0.0.1:8000/api/plans",
      },
    ];
  },
};

export default config;
