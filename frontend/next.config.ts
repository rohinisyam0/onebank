import type { NextConfig } from "next";
const backend = process.env.ONEBANK_BACKEND_INTERNAL_URL || "http://127.0.0.1:8000";
const nextConfig: NextConfig = {
  async rewrites() {
    return [
      { source: "/api/:path*", destination: `${backend}/api/:path*` },
      { source: "/health", destination: `${backend}/health` }
    ];
  }
};
export default nextConfig;
