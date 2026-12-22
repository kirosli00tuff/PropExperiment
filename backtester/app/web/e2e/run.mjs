// End-to-end pass of the built app against the real pfb.api on SYNTHETIC data only.
//
//   cd app/web && npm ci --include=dev && npm run build      (dist must exist)
//   node e2e/run.mjs [shots-dir]            (default ~/.cache/pfb/app_e2e/shots)
//
// It starts e2e/scratch_world.py (a temporary repository, ledger and runs dir under ~/.cache/pfb/app_e2e;
// fictional closed windows), drives Chromium through every screen and writes PNGs (1440x900,
// device scale factor 2). It never POSTs /runs/confirm: the confirm box is shot and left. The token lives only in
// this process. Needs `uv`, and a Chromium (CHROME_BIN, else the Playwright cache).
import { spawn, execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = resolve(HERE, "../../..");
const SHOTS = resolve(process.argv[2] ?? join(homedir(), ".cache/pfb/app_e2e/shots"));
const SCRATCH = join(homedir(), ".cache/pfb/app_e2e");
const CHROME = process.env.CHROME_BIN ?? firstChrome();
const problems = [];
const MAX_PNG_BYTES = 1_000_000;
mkdirSync(SHOTS, { recursive: true });
mkdirSync(SCRATCH, { recursive: true });

function firstChrome() {
  const root = join(homedir(), ".cache/ms-playwright");
  const dirs = existsSync(root) ? readdirSync(root).filter((d) => /^chromium-\d+$/.test(d)).sort() : [];
  return dirs.length ? join(root, dirs[dirs.length - 1], "chrome-linux64/chrome") : undefined;
}

function startWorld() {
  const dir = join(SCRATCH, `world-${Date.now()}`);
  const child = spawn("uv", ["run", "--no-sync", "python", join(HERE, "scratch_world.py"), dir], { cwd: REPO, stdio: ["ignore", "pipe", "pipe"] });
  return new Promise((ok, fail) => {
    let buf = "";
    const timer = setTimeout(() => fail(new Error("world did not start in 180 s")), 180000);
    child.stdout.on("data", (d) => {
      buf += d;
      const m = buf.match(/WORLD_URL (\S+)/);
      if (m) { clearTimeout(timer); ok({ child, url: m[1], runId: buf.match(/WORLD_RUN (\S+)/)?.[1] }); }
    });
    child.stderr.on("data", (d) => { if (/Traceback|Error/.test(String(d))) problems.push("world: " + String(d).slice(0, 200)); });
    child.on("exit", (c) => { if (c) fail(new Error("world exited " + c)); });
  });
}

const world = await startWorld();
const browser = await chromium.launch({ executablePath: CHROME, args: ["--no-sandbox"] });
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
const page = await ctx.newPage();
page.setDefaultTimeout(20000);
page.on("console", (m) => { if (m.type() === "error") problems.push("console: " + m.text().slice(0, 200)); });
page.on("pageerror", (e) => problems.push("pageerror: " + String(e).slice(0, 200)));
page.on("response", (r) => {
  const u = r.url().replace(/\?.*/, "");
  if (u.includes("/api/") && r.status() >= 400) problems.push(`HTTP ${r.status()} ${r.request().method()} ${u.replace(/^.*\/api\/v1/, "")}`);
  if (r.request().method() === "POST" && u.endsWith("/runs/confirm")) throw new Error("the e2e must never POST /runs/confirm");
});
await page.route("**/runs/confirm", (route) => route.abort()); // belt and braces: a trial can never start from here

const shot = async (name, opts = {}) => {
  await page.getByTestId("busy-banner").waitFor({ state: "hidden", timeout: 15000 }).catch(() => problems.push(`busy banner still up at ${name}`));
  await page.waitForTimeout(700);
  const file = join(SHOTS, `${name}.png`);
  await page.screenshot({ path: file, ...opts });
  if (statSync(file).size > MAX_PNG_BYTES) {
    // Palette-reduce (ImageMagick) so every PNG stays under 1 MB; the UI colours are few.
    try { execFileSync("convert", [file, "-colors", "256", `PNG8:${file}`]); } catch { problems.push(`${name}.png is over 1 MB and ImageMagick convert is not available`); }
    if (statSync(file).size > MAX_PNG_BYTES) problems.push(`${name}.png is still over 1 MB`);
  }
  console.log("shot", name);
};
const step = async (label, fn) => {
  try { await fn(); } catch (e) {
    problems.push(`${label}: ${String(e).split("\n")[0]}`);
    console.log("FAIL", label, String(e).split("\n")[0]);
    await page.screenshot({ path: join(SCRATCH, `fail_${label.replace(/\W+/g, "_")}.png`), fullPage: true }).catch(() => {});
    console.log("  page text:", (await page.evaluate(() => document.body.innerText).catch(() => "")).replace(/\s+/g, " ").slice(-700));
  }
};
const text = (loc) => loc.innerText();

try {
  await page.goto(world.url);
  await page.getByRole("button", { name: "About" }).waitFor();
  await shot("backtest_fresh");

  await step("strategy", async () => {
    await page.getByRole("button", { name: "Template" }).click();
    await page.getByRole("button", { name: "Use as my strategy" }).click();
    await page.getByRole("button", { name: "Save and read SPEC" }).click();
    await page.getByTestId("sha").waitFor();
  });
  await step("check", async () => {
    await page.getByRole("button", { name: "Check (free, N unchanged)" }).click();
    await page.getByRole("button", { name: "Cancel", exact: true }).click({ timeout: 8000 }).then(async () => {
      await shot("cancel_dialog");
      await page.getByRole("button", { name: "Keep running" }).click();
    }, () => problems.push("check finished before the cancel dialog could be shot"));
    await page.getByTestId("check-n").waitFor({ timeout: 180000 });
  });
  await page.getByText("Another action is running").waitFor({ state: "hidden", timeout: 30000 }).catch(() => {});
  await shot("backtest_after_check", { fullPage: true });

  await step("closed window", async () => {
    const closed = page.getByTestId("window-closed").first();
    await closed.waitFor();
    await closed.scrollIntoViewIfNeeded();
    await shot("backtest_closed_window");
  });

  await step("preview", async () => {
    await page.getByLabel("Statement", { exact: true }).fill("Synthetic walk-through: the entry rule has a positive expectancy after costs.");
    await page.getByLabel("Event stance").fill("Synthetic walk-through: the strategy trades outside the release minutes.");
    await page.getByRole("button", { name: /Preview the hypothesis/ }).click();
    const outcome = await Promise.race([
      page.getByTestId("preview").waitFor({ timeout: 120000 }).then(() => "preview"),
      page.getByRole("alert").first().waitFor({ timeout: 120000 }).then(() => "alert"),
    ]);
    if (outcome === "alert") throw new Error("preview refused: " + (await page.getByRole("alert").allInnerTexts()).join(" | ").slice(0, 400));
    await page.getByTestId("preview").scrollIntoViewIfNeeded();
    await shot("backtest_preview", { fullPage: true });
    // The upload and its hypothesis are committed in the SCRATCH repository only (never a push), then the confirm box shows.
    await page.getByRole("button", { name: "Commit these files" }).click();
    await shot("commit_dialog");
    await page.getByRole("button", { name: "Commit (no push)" }).click();
    await page.getByTestId("confirm-box").waitFor({ timeout: 60000 });
    await page.getByTestId("confirm-box").scrollIntoViewIfNeeded();
    await shot("backtest_preview_confirm", { fullPage: true });
  });

  // A second and third synthetic run (the check path) so Runs has rows to filter and open.
  await step("more checks", async () => {
    for (let i = 0; i < 2; i++) {
      await page.getByRole("button", { name: "Check (free, N unchanged)" }).click();
      await page.getByRole("button", { name: /Checking/ }).waitFor({ timeout: 10000 }).catch(() => {});
      await page.getByRole("button", { name: "Check (free, N unchanged)" }).waitFor({ timeout: 180000 });
    }
  });

  await step("runs", async () => {
    await page.getByRole("link", { name: "Runs", exact: true }).click();
    await page.getByRole("table", { name: "Runs" }).waitFor();
    await shot("runs");
  });
  await step("results", async () => {
    // The first run of the world carries the `pfb prop` outputs (see scratch_world.py), so open that one.
    await page.getByRole("table", { name: "Runs" }).locator("tbody tr", { hasText: world.runId }).first().click();
    await page.getByTestId("kpi-dsr").waitFor();
    for (const [id, label] of [["prop", "Prop cockpit"], ["metrics", "Metrics"], ["periods", "Periods"], ["trades", "Trades analysis"], ["list", "List of trades"], ["assumptions", "Assumptions"]]) {
      await page.getByRole("link", { name: label, exact: true }).click();
      await page.waitForTimeout(1200);
      await shot(`results_${id}`, { fullPage: true });
    }
    await page.getByRole("link", { name: "List of trades", exact: true }).click();
    await page.getByRole("row", { name: "trade 3" }).click();
    await page.waitForTimeout(2500);
    await page.evaluate(() => window.scrollTo(0, 0));
    await shot("results_price_chart");
  });
  await step("about", async () => {
    await page.getByRole("button", { name: "About" }).click();
    await shot("about");
    await page.getByRole("button", { name: "Close" }).click();
  });
} finally {
  const report = `${problems.length} problem(s)`;
  console.log(report);
  for (const p of problems) console.log(" -", p);
  await browser.close();
  world.child.kill("SIGTERM");
}
