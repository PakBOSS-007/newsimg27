// Entry program for the news-image-20261127 bounty.
//
// The poster is already drawn and lives in this repository as
// entry.png (rendered by draw_poster.py). This program only copies
// it to the output directory the grader gives it, so the two runs
// the grader does write exactly the same bytes. It reads nothing
// else and uses no network.
import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const repoDir = process.env.MAKEFUN_BOT_DIR ?? ".";
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(outDir, { recursive: true });
copyFileSync(join(repoDir, "entry.png"), join(outDir, "entry.png"));
