import { Worker } from "worker_threads";
import { mkdirSync, readdirSync, statSync } from "fs";
import { join, resolve, dirname } from "path";
import { fileURLToPath } from "url";
import { isSupportedImage, resolveOutputDir } from "./helpers.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const WORKER_PATH = join(__dirname, "worker.js");

function readJsonFromStdin() {
    return new Promise((res, rej) => {
        let data = "";
        process.stdin.setEncoding("utf8");
        process.stdin.on("data", chunk => (data += chunk));
        process.stdin.on("end", () => {
            try {
                res(JSON.parse(data));
            } catch (e) {
                rej(e);
            }
        });
    });
}

function collectImages(paths) {
    const images = [];
    for (const p of paths) {
        const abs = resolve(p);
        try {
            const stat = statSync(abs);
            if (stat.isDirectory()) {
                collectFromDir(abs, images);
            } else if (isSupportedImage(abs)) {
                images.push(abs);
            }
        } catch {
        }
    }
    return images;
}

function collectFromDir(dir, images) {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const full = join(dir, entry.name);
        if (entry.isDirectory()) {
            collectFromDir(full, images);
        } else if (isSupportedImage(full)) {
            images.push(full);
        }
    }
}

async function runWorker(task) {
    return new Promise((res) => {
        const worker = new Worker(WORKER_PATH, { workerData: { task } });
        worker.on("message", res);
        worker.on("error", (err) => res({ status: "error", inputPath: task.inputPath, error: err.message }));
    });
}

async function main() {
    const config = await readJsonFromStdin();
    const {
        paths,
        quality = 90,
        width = null,
        keepAspect = true,
        destinationMode = "webp_folder",
        customDir = null,
        existingFiles = "rename",
        parallelism = 4,
    } = config;

    const images = collectImages(paths);
    const total = images.length;

    process.stdout.write(JSON.stringify({ type: "total", total }) + "\n");

    let completed = 0;
    const queue = [...images];

    async function processNext() {
        while (queue.length > 0) {
            const inputPath = queue.shift();
            const outputDir = resolveOutputDir(inputPath, destinationMode, customDir);
            mkdirSync(outputDir, { recursive: true });

            const task = { inputPath, outputDir, quality, width, keepAspect, existingFiles };
            const result = await runWorker(task);

            completed++;
            process.stdout.write(JSON.stringify({ type: "progress", completed, total, result }) + "\n");
        }
    }

    const workers = Array.from({ length: Math.min(parallelism, total || 1) }, processNext);
    await Promise.all(workers);

    process.stdout.write(JSON.stringify({ type: "done" }) + "\n");
}

main().catch(err => {
    process.stderr.write(JSON.stringify({ type: "fatal", error: err.message }) + "\n");
    process.exit(1);
});
