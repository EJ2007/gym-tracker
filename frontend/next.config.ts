import type { NextConfig } from "next";

const config: NextConfig = {
  devIndicators: false,
  async rewrites() {
    // Keep the browser request and its demo cookie on the dashboard's origin.
    return [{
      source: "/api/progress/weekly",
      destination: "http://127.0.0.1:8000/api/progress/weekly",
    }];
  },
};

export default config;
