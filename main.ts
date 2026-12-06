// Copies the rendered poster next to this file into MAKEFUN_OUTPUT_DIR.
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const targetDir = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "out");

if (!existsSync(source)) {
  console.error(`entry.png not found beside main.ts (looked in ${here})`);
  process.exit(1);
}

mkdirSync(targetDir, { recursive: true });
const destination = join(targetDir, "entry.png");
copyFileSync(source, destination);
console.log(`poster written to ${destination}`);
