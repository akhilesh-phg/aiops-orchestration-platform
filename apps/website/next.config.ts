import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  devIndicators: false,
  output: "export",
  transpilePackages: ["@aiops/ui", "@aiops/theme"],
  images: {
    unoptimized: true,
  },
  trailingSlash: true,
};

export default nextConfig;
