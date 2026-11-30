// Écrit web/.env.local à partir de la base Supabase locale (`supabase status`) et de .env.example.
// Usage : npm run db:env   (après npm run db:start)
// Les variables déjà présentes dans .env.local et absentes de .env.example sont conservées.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const webDir = join(dirname(fileURLToPath(import.meta.url)), "..");

function parseEnv(text) {
    const vars = new Map();
    for (const line of text.split("\n")) {
        const match = line.match(/^([A-Z0-9_]+)=(.*)$/);
        if (match) vars.set(match[1], match[2]);
    }
    return vars;
}

const status = JSON.parse(
    execFileSync("npx", ["supabase", "status", "-o", "json"], {
        cwd: webDir,
        encoding: "utf8",
        stdio: ["ignore", "pipe", "ignore"],
    })
);
if (!status.API_URL || !status.ANON_KEY) {
    console.error("Supabase local introuvable : lance d'abord `npm run db:start`.");
    process.exit(1);
}

const example = parseEnv(readFileSync(join(webDir, ".env.example"), "utf8"));
const localPath = join(webDir, ".env.local");
const current = existsSync(localPath) ? parseEnv(readFileSync(localPath, "utf8")) : new Map();

const merged = new Map([...example, ...current]);
merged.set("NEXT_PUBLIC_SUPABASE_URL", status.API_URL);
merged.set("NEXT_PUBLIC_SUPABASE_ANON_KEY", status.ANON_KEY);

const lines = ["# Généré par `npm run db:env` (base Supabase locale). Ne pas commiter."];
for (const [key, value] of merged) lines.push(`${key}=${value}`);
writeFileSync(localPath, lines.join("\n") + "\n");
console.log(`web/.env.local écrit (${merged.size} variables, Supabase ${status.API_URL}).`);
