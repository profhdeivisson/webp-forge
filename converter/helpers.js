import { existsSync } from "fs";
import { basename, dirname, join, extname } from "path";

const SUPPORTED_EXTENSIONS = new Set([".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif"]);

export function isSupportedImage(filePath) {
    return SUPPORTED_EXTENSIONS.has(extname(filePath).toLowerCase());
}

export async function buildOutputPath(inputPath, outputDir, existingFiles) {
    const name = basename(inputPath, extname(inputPath));
    const base = join(outputDir, `${name}.webp`);

    if (!existsSync(base)) {
        return base;
    }

    if (existingFiles === "overwrite") {
        return base;
    }

    if (existingFiles === "ignore") {
        return null;
    }

    let counter = 1;
    while (true) {
        const candidate = join(outputDir, `${name}-${counter}.webp`);
        if (!existsSync(candidate)) {
            return candidate;
        }
        counter++;
    }
}

export function resolveOutputDir(inputPath, destinationMode, customDir) {
    const inputDir = dirname(inputPath);

    if (destinationMode === "same") {
        return inputDir;
    }

    if (destinationMode === "custom" && customDir) {
        return customDir;
    }

    return join(inputDir, "webp");
}
