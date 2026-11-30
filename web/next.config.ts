import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import type { NextConfig } from "next";

/**
 * Le site lit aussi le .env de la racine du dépôt (LLM_PROVIDER, LLM_MODEL, OPENAI_API_KEY…),
 * partagé avec l'assistant Python. Variables côté serveur uniquement ; celles déjà définies
 * (web/.env.local, environnement du shell) restent prioritaires.
 */
function loadRootEnv(): void {
  const file = path.resolve(process.cwd(), "..", ".env");
  if (!existsSync(file)) return;
  for (const line of readFileSync(file, "utf8").split("\n")) {
    const match = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/);
    if (match && process.env[match[1]] === undefined) {
      process.env[match[1]] = match[2].replace(/^(['"])(.*)\1$/, "$2");
    }
  }
}

loadRootEnv();

const nextConfig: NextConfig = {
  reactCompiler: true,
};

export default nextConfig;
