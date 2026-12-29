/**
 * UI Frame-Drop & RAM Usage Linter (Node.js ES Module).
 *
 * Kiểm tra trực tiếp pipeline render của frontend (`player.js`, `grid-view.js`,
 * `output-view.js`) để đảm bảo:
 *   1. Tốc độ khung hình không drop xuống dưới ngưỡng tối thiểu (mặc định 10 FPS,
 *      tức thời gian render mỗi frame <= 100 ms).
 *   2. Mức sử dụng RAM hệ thống không chạm ngưỡng nguy hiểm (mặc định 90% sẽ ngắt ngay).
 *
 * Cách chạy:
 *   node scripts/lint_ui_fps.mjs [--min-fps 10] [--max-ram 90] [--traces <file.json>]
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { performance } from "node:perf_hooks";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");

function parseArgs(argv) {
    const opts = { minFps: 10, maxRam: 90, tracesPath: null };
    for (let i = 0; i < argv.length; i++) {
        const arg = argv[i];
        if (arg === "--min-fps" && argv[i + 1]) {
            opts.minFps = Number(argv[++i]);
        } else if (arg === "--max-ram" && argv[i + 1]) {
            opts.maxRam = Number(argv[++i]);
        } else if (arg === "--traces" && argv[i + 1]) {
            opts.tracesPath = argv[++i];
        }
    }
    return opts;
}

export function getSystemRamUsagePercent() {
    const total = os.totalmem();
    if (!total) return 0;
    const free = os.freemem();
    return ((total - free) / total) * 100;
}

function assertRamSafe(maxRamPercent, context) {
    const usedPct = getSystemRamUsagePercent();
    if (usedPct >= maxRamPercent) {
        console.error(
            `[RAM GUARD] Ngắt khẩn cấp tại "${context}": RAM hệ thống đạt ${usedPct.toFixed(1)}% (ngưỡng ngắt: ${maxRamPercent}%).`
        );
        process.exit(2);
    }
    return usedPct;
}

/** DOM shim tối giản để nạp trực tiếp các module frontend mà không cần trình duyệt. */
function installDomShim() {
    class MockElement {
        constructor(tag = "div") {
            this.tagName = tag.toUpperCase();
            this.className = "";
            this.textContent = "";
            this.hidden = false;
            this.dataset = {};
            this.children = [];
            this.clientWidth = 800;
            this.clientHeight = 800;
            this._classes = new Set();
            this.style = {
                _props: new Map(),
                setProperty(k, v) {
                    this._props.set(k, String(v));
                },
            };
            this.classList = {
                toggle: (name, force) => {
                    if (force === undefined) {
                        if (this._classes.has(name)) this._classes.delete(name);
                        else this._classes.add(name);
                    } else if (force) {
                        this._classes.add(name);
                    } else {
                        this._classes.delete(name);
                    }
                },
            };
        }
        append(...nodes) {
            this.children.push(...nodes);
        }
        replaceChildren(...nodes) {
            this.children = [...nodes];
        }
        remove() {}
        addEventListener() {}
    }

    const elements = new Map([
        ["grid", new MockElement("div")],
        ["grid-area", new MockElement("div")],
        ["legend-fog", new MockElement("div")],
        ["output-panel", new MockElement("section")],
        ["output-text", new MockElement("pre")],
    ]);

    globalThis.document = {
        getElementById: (id) => elements.get(id) ?? new MockElement("div"),
        createElement: (tag) => new MockElement(tag),
    };
    globalThis.ResizeObserver = class {
        observe() {}
        disconnect() {}
    };
}

/** Tạo kịch bản stress 10x10 (kích thước tối đa theo đặc tả) với 5 nạn nhân, fog & hazard. */
function buildSyntheticStressTrace(stepCount = 400) {
    const rows = 10;
    const cols = 10;
    const cells = Array.from({ length: rows }, (_, r) =>
        Array.from({ length: cols }, (_, c) => ((r + c) % 7 === 0 ? "H" : "E"))
    );
    const victims = [
        [0, 9],
        [3, 5],
        [5, 2],
        [7, 8],
        [9, 9],
    ];
    for (const [r, c] of victims) cells[r][c] = "V";

    const robots = [
        { id: "R1", start: [0, 0], battery: 99, can_enter_hazard: true },
        { id: "R2", start: [9, 0], battery: 99, can_enter_hazard: true },
    ];
    const hazard = [4, 4];
    const steps = [];
    let r = 0;
    let c = 0;
    let battery = 99;

    for (let i = 0; i < stepCount; i++) {
        if (i % 15 === 0) {
            steps.push({
                type: "reveal",
                robot_id: "R1",
                cells: [
                    [r, c],
                    [Math.min(rows - 1, r + 1), c],
                    [r, Math.min(cols - 1, c + 1)],
                ],
            });
            continue;
        }
        if (i % 20 === 0) {
            steps.push({
                type: "hazard_move",
                to: [i % rows, (i * 3) % cols],
            });
            continue;
        }
        if (c + 1 < cols && r % 2 === 0) c++;
        else if (c - 1 >= 0 && r % 2 === 1) c--;
        else r = (r + 1) % rows;

        battery = Math.max(1, battery - 1);
        steps.push({ type: "move", robot_id: "R1", to: [r, c], battery });
    }
    for (const [vr, vc] of victims) {
        steps.push({ type: "rescue", robot_id: "R1", at: [vr, vc] });
    }

    return {
        name: "synthetic_10x10_stress",
        setup: { cells, robots, hazard },
        fog: true,
        steps,
    };
}

function benchmarkTrace(trace, modules, maxRamPercent) {
    const { stateAt, speedToDelay, gridView, outputView } = modules;
    const { setup, steps, fog } = trace;
    const totalFrames = Math.max(1, steps.length + 1);
    const frameTimesMs = [];
    let peakRamPct = getSystemRamUsagePercent();

    // Warm-up 3 khung hình để tránh lệch JIT cold-start
    for (let w = 0; w < Math.min(3, totalFrames); w++) {
        const view = stateAt(setup, steps, w, Boolean(fog));
        gridView.render({
            ...view,
            editable: false,
            moveDuration: Math.min(300, speedToDelay(10) * 0.8),
            pulse: null,
        });
    }

    for (let idx = 0; idx < totalFrames; idx++) {
        if (idx % 25 === 0) {
            peakRamPct = Math.max(
                peakRamPct,
                assertRamSafe(maxRamPercent, `${trace.name}#frame-${idx}`)
            );
        }

        const t0 = performance.now();
        const view = stateAt(setup, steps, idx, Boolean(fog));
        const prevStep = idx > 0 ? steps[idx - 1] : null;
        const pulse = prevStep && prevStep.type === "rescue" ? prevStep.at : null;

        gridView.render({
            ...view,
            editable: false,
            moveDuration: Math.min(300, speedToDelay(10) * 0.8),
            pulse,
        });
        outputView.render({
            mode: "playing",
            result: { fog: Boolean(fog), output: trace.output ?? null },
            steps,
        });
        const elapsedMs = performance.now() - t0;
        frameTimesMs.push(elapsedMs);
    }

    const totalMs = frameTimesMs.reduce((a, b) => a + b, 0);
    const avgMs = totalMs / frameTimesMs.length;
    const maxMs = Math.max(...frameTimesMs);
    const sorted = [...frameTimesMs].sort((a, b) => a - b);
    const p95Ms = sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * 0.95))];

    // FPS hiệu dụng tính từ thời gian render khung hình (chặn trên 1000 FPS để hiển thị gọn)
    const minFps = maxMs > 0 ? Math.min(1000, 1000 / maxMs) : 1000;
    const p95Fps = p95Ms > 0 ? Math.min(1000, 1000 / p95Ms) : 1000;
    const avgFps = avgMs > 0 ? Math.min(1000, 1000 / avgMs) : 1000;

    return {
        name: trace.name,
        frames: totalFrames,
        avgMs,
        p95Ms,
        maxMs,
        avgFps,
        p95Fps,
        minFps,
        peakRamPct,
    };
}

async function main() {
    const opts = parseArgs(process.argv.slice(2));
    assertRamSafe(opts.maxRam, "startup");

    installDomShim();

    const playerMod = await import(
        pathToFileURL(path.join(REPO_ROOT, "frontend/js/player.js")).href
    );
    const gridViewMod = await import(
        pathToFileURL(path.join(REPO_ROOT, "frontend/js/grid-view.js")).href
    );
    const outputViewMod = await import(
        pathToFileURL(path.join(REPO_ROOT, "frontend/js/output-view.js")).href
    );

    const modules = {
        stateAt: playerMod.stateAt,
        speedToDelay: playerMod.speedToDelay,
        gridView: gridViewMod,
        outputView: outputViewMod,
    };

    const traces = [buildSyntheticStressTrace(400)];
    if (opts.tracesPath && fs.existsSync(opts.tracesPath)) {
        const external = JSON.parse(fs.readFileSync(opts.tracesPath, "utf-8"));
        if (Array.isArray(external)) traces.push(...external);
    }

    const maxFrameBudgetMs = 1000 / opts.minFps;
    let failed = false;

    for (const trace of traces) {
        const report = benchmarkTrace(trace, modules, opts.maxRam);
        const passed = report.minFps >= opts.minFps;
        const tag = passed ? "PASS" : "FAIL";
        console.log(
            `[UI FPS LINT] [${tag}] ${report.name}: ` +
                `frames=${report.frames}, ` +
                `min_fps=${report.minFps.toFixed(1)} (ngưỡng >= ${opts.minFps}), ` +
                `p95_fps=${report.p95Fps.toFixed(1)}, ` +
                `max_frame=${report.maxMs.toFixed(2)}ms (ngưỡng <= ${maxFrameBudgetMs.toFixed(1)}ms), ` +
                `peak_ram=${report.peakRamPct.toFixed(1)}% (< ${opts.maxRam}%)`
        );
        if (!passed) failed = true;
    }

    if (failed) {
        console.error(
            `[UI FPS LINT] Thất bại: phát hiện khung hình tụt xuống dưới ${opts.minFps} FPS.`
        );
        process.exit(1);
    }
}

main().catch((err) => {
    console.error("[UI FPS LINT] Lỗi thực thi:", err);
    process.exit(1);
});
