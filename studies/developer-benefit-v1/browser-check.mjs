// Rehearse the preview only. Never write or import participant responses.
import { strict as assert } from "node:assert";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(
  new URL("../../web/package.json", import.meta.url),
);
const { chromium, firefox, webkit } = require("playwright");
const { AxeBuilder } = require("@axe-core/playwright");
const folder = resolve(process.argv[2] || "reports/milestone-7/sessions");
const url = pathToFileURL(resolve(folder, "preview.html")).href;
const screenshot = process.argv[3];
const snap = async (page, engine, name) => {
  if (screenshot && engine === "chromium")
    await page.screenshot({
      path: resolve(screenshot, name + ".png"),
      fullPage: true,
    });
};
async function inspect(page) {
  if (page.context().browser().browserType() !== chromium) return;
  // Axe scans run outside Playwright's action timeout and the simulated page clock.
  let timer;
  try {
    const results = await Promise.race([
      new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
        .analyze(),
      new Promise((_, reject) => {
        timer = setTimeout(
          () =>
            reject(new Error("Study accessibility scan exceeded 30 seconds")),
          30_000,
        );
      }),
    ]);
    assert.deepEqual(
      results.violations.map((r) => [r.id, r.nodes.map((n) => n.target)]),
      [],
    );
  } finally {
    clearTimeout(timer);
  }
}
for (const engine of [chromium, firefox, webkit]) {
  // Match the walkthrough's full Chromium build for offline accessibility checks.
  const browser = await engine.launch({
    headless: true,
    channel: engine === chromium ? "chromium" : undefined,
  });
  try {
    const context = await browser.newContext({
      viewport: { width: 1380, height: 880 },
      acceptDownloads: true,
    });
    const page = await context.newPage();
    const keyboard = engine === webkit && !process.env.WEBKIT_POINTER;
    async function choose(input) {
      if (keyboard) await input.press("Space");
      else await input.check();
      assert(await input.isChecked());
    }
    async function activate(button) {
      if (keyboard) await button.press("Enter");
      else await button.click();
    }
    const faults = [];
    page.on("pageerror", (err) => faults.push(err.message));
    page.on("request", (request) => {
      if (
        !request.url().startsWith("file:") &&
        !request.url().startsWith("blob:")
      )
        faults.push(request.url());
    });
    const action = (name) => page.getByRole("button", { name });
    async function consent() {
      await page.getByText("Preview only", { exact: true }).waitFor();
      assert(await page.locator("#begin").isDisabled());
      await choose(page.getByRole("checkbox"));
      await activate(page.locator("#begin"));
    }
    await page.clock.install();
    await page.goto(url);
    await snap(page, engine.name(), "intro");
    await inspect(page);
    await consent();
    await activate(action("Start task 1"));
    await snap(page, engine.name(), "review");
    assert.equal(await page.locator(".advice").count(), 0);
    await inspect(page);
    await choose(page.getByRole("radio", { name: "test_receipt" }));
    await choose(page.getByRole("radio", { name: "High" }));
    await choose(page.getByRole("radio", { name: "No", exact: true }));
    await activate(action("Submit decision"));
    await activate(action("Start task 2"));
    await page.getByText("passes.py::allowance", { exact: true }).waitFor();
    await snap(page, engine.name(), "assisted");
    await inspect(page);
    await page.setViewportSize({ width: 360, height: 760 });
    await snap(page, engine.name(), "narrow");
    // An element 361 px from the left would be horizontally clipped on the narrow screen.
    for (const el of await page.locator(".workspace,pre,form,.route").all()) {
      const box = await el.boundingBox();
      assert(box.x + box.width <= 361);
    }
    await activate(action("Pass"));
    await activate(action("Start task 3"));
    await page.getByText("Room capacity").waitFor();
    assert.equal(await page.locator(".route").count(), 4);
    await page.clock.fastForward(181000);
    await page.getByText(/time expired/i).waitFor();
    await activate(action("Start task 4"));
    await page.getByText("Label formats").waitFor();
    assert.equal(await page.locator(".advice").count(), 0);
    await choose(page.getByRole("radio", { name: "None of these" }));
    await choose(page.getByRole("radio", { name: "Low" }));
    await choose(page.getByRole("radio", { name: "Yes", exact: true }));
    await activate(action("Submit decision"));
    const event = page.waitForEvent("download");
    await activate(action("Download practice file"));
    const download = await event;
    assert.equal(download.suggestedFilename(), "preview.json");
    const chunks = [];
    for await (const chunk of await download.createReadStream())
      chunks.push(chunk);
    const data = JSON.parse(Buffer.concat(chunks).toString("utf8"));
    assert.equal(data.slot, "preview");
    assert.equal(data.consent, false);
    assert.deepEqual(
      data.trials.map((t) => t.condition),
      ["source", "assisted", "assisted", "source"],
    );
    assert.deepEqual(
      data.trials.map((t) => t.status),
      ["answered", "pass", "timeout", "answered"],
    );
    assert.deepEqual(
      data.trials.map((t) => t.pick),
      ["test_receipt", null, null, "none"],
    );
    assert.deepEqual(
      data.trials.map((t) => t.skip_suite),
      [false, null, null, true],
    );
    assert.equal(data.trials[2].ms, 180000);
    assert(
      data.trials.every(
        (t) => Number.isInteger(t.ms) && t.ms > 0 && t.ms <= 180000,
      ),
    );
    await activate(action("Clear this page"));
    await page.getByText("Answers cleared").waitFor();
    await page.setViewportSize({ width: 1380, height: 880 });
    await page.goto(
      pathToFileURL(resolve(folder, "preview-inverse.html")).href,
    );
    await consent();
    await activate(action("Start task 1"));
    assert.equal(await page.locator(".route").count(), 4);
    await activate(action("Pass"));
    await activate(action("Start task 2"));
    await activate(action("Pass"));
    await activate(action("Start task 3"));
    await activate(action("Pass"));
    await activate(action("Start task 4"));
    await page.getByText("No tests recommended", { exact: false }).waitFor();
    await inspect(page);
    await activate(action("Submit decision"));
    assert.equal(await page.locator("#timer").count(), 1);
    await page.keyboard.press("Escape");
    await action("Stop and discard answers").focus();
    await page.keyboard.press("Enter");
    await page.clock.fastForward(181000);
    await page.getByText("Answers cleared").waitFor();
    assert.equal(await page.getByRole("button").count(), 0);
    assert.deepEqual(faults, []);
    console.log(engine.name(), keyboard ? "keyboard" : "pointer", "passed");
    await context.close();
  } finally {
    await browser.close();
  }
}
