import sharp from "sharp";
import { workerData, parentPort } from "worker_threads";
import { statSync } from "fs";
import { buildOutputPath } from "./helpers.js";

const { task } = workerData;

async function convert() {
    const { inputPath, outputDir, quality, width, keepAspect, existingFiles } = task;

    const outputPath = await buildOutputPath(inputPath, outputDir, existingFiles);

    if (outputPath === null) {
        parentPort.postMessage({ status: "skipped", inputPath });
        return;
    }

    try {
        let pipeline = sharp(inputPath);

        if (width && width > 0) {
            pipeline = pipeline.resize(width, null, {
                withoutEnlargement: true,
                fit: "inside",
            });
        }

        await pipeline
            .webp({ quality: quality || 90 })
            .toFile(outputPath);

        const inputStat = statSync(inputPath);
        const outputStat = statSync(outputPath);

        parentPort.postMessage({
            status: "ok",
            inputPath,
            outputPath,
            inputSize: inputStat.size,
            outputSize: outputStat.size,
        });
    } catch (err) {
        parentPort.postMessage({
            status: "error",
            inputPath,
            error: err.message,
        });
    }
}

convert();
