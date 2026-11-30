// Entry point: copy the pre-drawn kitten picture to the grader's output dir.
// Node 22 standard library only: no network, no shell, no child processes.
import { copyFileSync, chmodSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dest = join(outDir, "entry.png");
copyFileSync(join(here, "entry.png"), dest);
chmodSync(dest, 0o644);
