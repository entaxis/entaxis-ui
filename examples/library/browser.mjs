// An isolated issuer and browser driver. No application state or loan logic lives here.
import assert from "node:assert/strict";
import { createHash, generateKeyPairSync, sign } from "node:crypto";
import { execFileSync, spawn } from "node:child_process";
import { once } from "node:events";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { createInterface } from "node:readline";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const [realize, spec, out, mode] = process.argv.slice(2);
const demo = mode === "--demo";
const { publicKey, privateKey } = generateKeyPairSync("ed25519");
const given = out + "/given.json";
const key = publicKey.export({ format: "jwk" });
await writeFile(given, JSON.stringify({ params: { key } }));

function session(sub) {
  const part = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");
  const iat = Math.floor(Date.now() / 1000);
  const claims = { sub, iss: "https://library.invalid", aud: "entaxis-ui-library", iat, exp: iat + 300 };
  const message = part({ alg: "EdDSA", typ: "JWT" }) + "." + part(claims);
  return "Bearer " + message + "." + sign(null, Buffer.from(message), privateKey).toString("base64url");
}

const service = spawn(
  realize,
  [
    "-w",
    spec,
    "-w",
    "examples/library",
    "--closure",
    "entaxis-ui-library",
    "serve",
    "--system",
    "entaxis-ui-library/LibraryHost",
    "--port",
    "0",
    "--workers",
    "4",
    "--given",
    given,
    "--files",
    out + "/site",
  ],
  { stdio: ["ignore", "ignore", "pipe"] },
);
const stopped = once(service, "exit");
const messages = createInterface({ input: service.stderr });
const ready = new Promise((resolve, reject) => {
  messages.on("line", (line) => {
    const url = line.match(/serving entaxis-ui-library\/LibraryHost on (http:\/\/127\.0\.0\.1:\d+)/);
    if (url) resolve(url[1]);
    else console.error(line);
  });
  service.once("error", reject);
  service.once("exit", () => reject(new Error("Host exited before serving")));
});

let browser;
try {
  const origin = await ready;
  browser = await chromium.launch({
    headless: !demo && !process.env.HEADED,
    executablePath: process.env.CHROMIUM_PATH,
  });
  const unexpected = [];
  const actions = [];
  const receipts = [];
  const files = [];
  const screens = out + "/screens";
  await mkdir(screens, { recursive: true });

  // Keep the session at the transport boundary. No credentials enter page JS or recordings.
  async function reader(sub) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 830 } });
    page.setDefaultTimeout(5000);
    page.on("pageerror", (e) => unexpected.push(e.message));
    const fault = { dropCommit: false, dropLookup: false };
    await page.route("**/*", async (route) => {
      const url = new URL(route.request().url());
      if (url.origin !== origin) {
        unexpected.push("nonlocal request");
        return route.abort();
      }
      if (!/^\/(offer$|borrow$|receipts\/)/.test(url.pathname)) return route.continue();
      const headers = { ...route.request().headers(), authorization: session(sub) };
      if (url.pathname === "/borrow") {
        actions.push({ sub, body: route.request().postDataJSON() });
        if (fault.dropCommit) {
          fault.dropCommit = false;
          const outcome = await route.fetch({ headers });
          assert.ok(outcome.ok());
          return route.abort("timedout");
        }
      }
      if (url.pathname.startsWith("/receipts/")) {
        receipts.push(url.pathname.slice("/receipts/".length));
        if (fault.dropLookup) {
          fault.dropLookup = false;
          return route.abort("timedout");
        }
      }
      return route.continue({ headers });
    });
    await page.goto(origin + "/index.html");
    return {
      page,
      fault,
      borrow: page.getByRole("button", { name: "Borrow", exact: true }),
      draft: page.getByLabel("Reading note"),
      refresh: page.getByRole("button", { name: "Refresh" }),
    };
  }

  async function see(reader, text, enabled) {
    await reader.page
      .getByRole("status")
      .and(reader.page.getByText(text, { exact: true }))
      .waitFor();
    assert.equal(await reader.borrow.isEnabled(), enabled);
  }

  async function screenshot(page, name) {
    const path = screens + "/" + name + ".png";
    const bytes = await page.screenshot({ path, fullPage: true });
    files.push({ name, sha256: createHash("sha256").update(bytes).digest("hex") });
  }

  const a = await reader("reader-a");
  const b = await reader("reader-b");
  if (demo) {
    console.log("Two sessions are open. Close both windows to end the fixture.");
    await Promise.all([once(a.page, "close"), once(b.page, "close")]);
  } else {
    await see(a, "One copy is available.", true);
    await see(b, "One copy is available.", true);
    const guest = await reader("guest");
    await see(guest, "A library membership is required.", false);
    await screenshot(guest.page, "guest");
    const command = JSON.stringify({ book: "state", revision: 0, request: "refused" });
    const submit = (headers) =>
      fetch(origin + "/borrow", {
        method: "POST",
        body: command,
        headers: { "content-type": "application/json", ...headers },
      });
    const anonymous = await submit({});
    assert.equal(anonymous.status, 401);
    const denied = await submit({ authorization: session("guest") });
    assert.equal(denied.status, 403);
    assert.equal((await denied.json()).reason, "forbidden");

    await a.page.keyboard.press("Tab");
    assert.ok(await a.borrow.evaluate((el) => el.matches(":focus-visible")));
    for (const width of [320, 375, 1280]) {
      await a.page.setViewportSize({ width, height: 830 });
      for (const colorScheme of ["light", "dark"]) {
        await a.page.emulateMedia({ colorScheme, reducedMotion: "reduce" });
        assert.ok(await a.page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        await screenshot(a.page, "ready-" + width + "-" + colorScheme);
      }
    }

    // I01 and I03. Dispatch two activations in one turn, lose the first acknowledgement
    // *after* the command committed, then lose the first receipt query.
    a.fault.dropCommit = true;
    a.fault.dropLookup = true;
    await a.borrow.evaluate((button) => {
      button.click();
      button.click();
    });
    await see(a, "Refresh to check the current status.", false);
    assert.equal(actions.length, 1);
    const sent = actions[0].body;
    assert.deepEqual(Object.keys(sent).sort(), ["book", "request", "revision"]);
    assert.equal(sent.book, "state");
    assert.equal(sent.revision, 0);
    assert.deepEqual(receipts, [sent.request]);
    await screenshot(a.page, "unknown");
    await a.refresh.click();
    await see(a, "You borrowed this book.", false);
    assert.deepEqual(receipts, [sent.request, sent.request]);
    assert.equal(actions.length, 1);
    await screenshot(a.page, "reconciled");

    // I02. Reader B still has the old view. Keyboard activation reaches the same command.
    await b.draft.fill("A note kept only in my tab");
    const [conflict] = await Promise.all([
      b.page.waitForResponse((response) => response.url() === origin + "/borrow"),
      b.borrow.press("Enter"),
    ]);
    assert.equal(conflict.status(), 409);
    assert.deepEqual(await conflict.json(), { reason: "conflict" });
    await see(b, "Another reader borrowed this book.", false);
    assert.ok(await b.refresh.evaluate((el) => el.matches(":focus-visible")));
    assert.equal(actions.length, 2);
    assert.equal(actions[1].body.revision, 0);
    assert.notEqual(actions[1].body.request, sent.request);
    assert.equal(await b.draft.inputValue(), "A note kept only in my tab");
    await screenshot(b.page, "conflict");
    const receipt = async (sub) =>
      (
        await fetch(origin + "/receipts/" + sent.request, { headers: { authorization: session(sub) } })
      ).json();
    const [mine, theirs] = await Promise.all([receipt("reader-a"), receipt("reader-b")]);
    assert.equal(mine.committed, true);
    assert.equal(theirs.committed, false);
    assert.equal(theirs.offer.revision, 1);
    assert.deepEqual(Object.keys(theirs.offer).sort(), [
      "action",
      "available",
      "book",
      "enabled",
      "label",
      "message",
      "revision",
    ]);
    assert.deepEqual(unexpected, []);
    const site = {};
    for (const file of ["index.html", "library.js", "library.css"]) {
      site[file] = createHash("sha256")
        .update(await readFile(out + "/site/" + file))
        .digest("hex");
    }
    const observed = {
      I01: { requests: actions.filter((a) => a.sub === "reader-a").length },
      I02: {
        revision: theirs.offer.revision,
        status: conflict.status(),
        loser: theirs.offer.message,
        draftPreserved: (await b.draft.inputValue()) === "A note kept only in my tab",
      },
      I03: {
        receipts: receipts.filter((id) => id === sent.request).length,
        resubmissions: actions.filter((a) => a.body.request === sent.request).length - 1,
        committed: mine.committed,
      },
      authorization: {
        anonymous: anonymous.status,
        guest: denied.status,
        receiptIsolation: !theirs.committed,
      },
    };
    const expected = {
      I01: { requests: 1 },
      I02: {
        revision: 1,
        status: 409,
        loser: "Another reader borrowed this book.",
        draftPreserved: true,
      },
      I03: { receipts: 2, resubmissions: 0, committed: true },
      authorization: { anonymous: 401, guest: 403, receiptIsolation: true },
    };
    assert.deepEqual(observed, expected);
    const evidence = {
      format: "ui-evidence/1",
      target: "web-interactive/1",
      timestamp: new Date().toISOString(),
      host: execFileSync(realize, ["--version"], { encoding: "utf8" }).trim(),
      definition: (await readFile(out + "/definition", "utf8")).trim(),
      environment: {
        browser: browser.version(),
        driver: require("playwright/package.json").version,
        platform: process.platform,
        arch: process.arch,
        widths: [320, 375, 1280],
        height: 830,
        ...(await a.page.evaluate(() => ({
          locale: navigator.language,
          scale: devicePixelRatio,
          fonts: [
            getComputedStyle(document.body).fontFamily,
            getComputedStyle(document.querySelector("h1")).fontFamily,
          ],
        }))),
      },
      policy: "One request in flight. Reconcile by reader and request before retry.",
      site,
      screenshots: files,
      fixtures: Object.keys(expected).map((fixture) => ({
        fixture,
        expected: expected[fixture],
        observed: observed[fixture],
        result: "pass",
      })),
    };
    await writeFile(out + "/browser.json", JSON.stringify(evidence, null, 2) + "\n");
    console.log("I01 I02 I03: pass. " + files.length + " screenshots. " + out + "/browser.json");
  }
} finally {
  await browser?.close();
  service.kill();
  await stopped;
}
