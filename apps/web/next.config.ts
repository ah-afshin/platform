import type { NextConfig } from "next";
import path from "node:path";

const config: NextConfig = {
  turbopack: { root: path.resolve(process.cwd(), "../..") },
  skipTrailingSlashRedirect: true,
  async rewrites() {
    return [
      "/auth/login/",
      "/auth/callback/",
      "/auth/logout/",
      "/auth/invitations/accept/",
      "/api/v1/me/",
      "/api/v1/teaching/",
      "/api/v1/teaching/:id/",
    ].map((source) => ({ source, destination: `http://api:8000${source}` }));
  },
};

export default config;
