part entaxis-ui-http-fixtures;

/// Exercise the generated page on a synthetic origin. All network requests are intercepted.
/// Assertions own the expected requests, independently of the emitted route table.
fn http_fixture_browser() -> String {
    js! """
        const assert = require("node:assert/strict");
        const fs = require("node:fs");
        const { chromium } = require("playwright");
        const read = name => fs.readFileSync(__dirname + "/" + name, "utf8");
        const home = "https://example.test";
        const cases = [
          "accepted", "lost", "refused", "anonymous", "expired", "invalid-reply",
          "query-denied", "forged-header", "traversal", "busy-refresh", "read-after-write",
          "switched", "switched-refresh", "switched-focus", "history", "same-user",
          "viewer-offline", "viewer-unknown", "viewer-expired", "logout"
        ];

        async function exercise(browser, mode) {
          const context = await browser.newContext({serviceWorkers: "block"});
          const page = await context.newPage();
          page.setDefaultTimeout(5000);
          const calls = [];
          const errors = [];
          let changed = false;
          let wrote = false;
          page.on("pageerror", error => errors.push(error.message));
          const model = JSON.parse(read("app.json"));
          const [list, add] = model.screens[0].elements;
          if (mode === "forged-header") add.input.principal = {from: "literal", value: "not-an-identity"};
          if (mode === "traversal") list.input.section = {from: "literal", value: ".."};
          await context.route("**/*", async route => {
            const req = route.request();
            const url = new URL(req.url());
            if (url.origin !== home) {
              errors.push("external request");
              return route.abort();
            }
            const path = url.pathname;
            if (path === "/") return route.fulfill({
              contentType: "text/html",
              body: '<span id="status"></span><div id="app"></div><script src="/app.js"></script>'
            });
            if (path === "/app.js") return route.fulfill({contentType: "text/javascript", body: read("app.js")});
            if (path === "/app.json") return route.fulfill({json: model});
            if (path === "/exit") return route.fulfill({body: "Logged out"});
            if (path.startsWith("/assets/")) return route.fulfill({contentType: "image/svg+xml", body: "<svg/>"});
            calls.push([req.method(), path, req.postData()]);
            if (req.headers().authorization) errors.push("credential header");
            if (path === "/session") {
              if (mode === "anonymous") return route.fulfill({status: 401, body: ""});
              return route.fulfill({json: {ok: true}});
            }
            if (path === "/viewer/central" && req.method() === "GET") {
              if (changed && mode === "viewer-offline") return route.abort();
              if (changed && mode === "viewer-expired") return route.fulfill({status: 401, body: ""});
              if (changed && mode === "viewer-unknown") return route.fulfill({json: {branch: "central"}});
              return route.fulfill({json: {branch: "central", member: changed ? "other" : "reader"}});
            }
            if (path === "/books/abc" && req.method() === "GET") {
              if (mode === "read-after-write" && wrote) {
                return route.fulfill({status: 403, json: {error: "REDACT_ME"}});
              }
              if (mode === "expired") return route.fulfill({status: 401, body: ""});
              if (mode === "query-denied") return route.fulfill({status: 403, json: {reason: "read-denied"}});
              if (mode === "invalid-reply") return route.fulfill({status: 200, body: "invalid"});
              return route.fulfill({json: [{title: "Blue"}]});
            }
            if (path === "/books/abc" && req.method() === "POST") {
              wrote = true;
              if (mode === "lost") return route.abort();
              if (mode === "refused") return route.fulfill({status: 409, json: {reason: "duplicate-item"}});
              if (mode === "busy-refresh") {
                await page.locator("[data-element=refresh]").evaluate(link => link.click());
              }
              return route.fulfill({contentType: "application/json", body: "null"});
            }
            errors.push("unexpected request");
            return route.abort();
          });

          await page.goto(home);
          assert.equal(await page.locator("body[data-done]").getAttribute("data-done"), "ok");
          assert.deepEqual(calls[0], ["POST", "/session", "{}"]);
          const business = () => calls.filter(([, path]) => path !== "/viewer/central");
          const notice = page.locator("[data-element=refused]");
          if (mode === "anonymous" || mode === "expired") {
            assert.equal(await page.locator("body").getAttribute("data-screen"), "away");
            assert.equal(await page.locator("button").count(), 0);
            assert.equal(await page.evaluate(() => window.appSession.steps.length), 0);
            assert.equal(business().length, mode === "expired" ? 2 : 1);
          } else if (["query-denied", "invalid-reply", "traversal"].includes(mode)) {
            const reasons = {
              "query-denied": /read denied/,
              "invalid-reply": /invalid JSON reply/,
              traversal: /invalid request inputs/
            };
            assert.match(await notice.innerText(), reasons[mode]);
            assert.equal(business().length, mode === "traversal" ? 1 : 2);
          } else if (mode.startsWith("switched") || mode.startsWith("viewer-") ||
                     ["history", "same-user", "logout"].includes(mode)) {
            const field = page.locator("input[name=title]");
            await field.fill("Private draft");
            changed = mode !== "same-user";
            if (mode === "logout") {
              const peer = await context.newPage();
              await peer.goto(home);
              await peer.locator("body[data-done=ok]").waitFor();
              await peer.locator("a[data-element=exit]").click();
              assert.equal(peer.url(), home + "/exit");
              await peer.close();
            } else if (mode === "history") {
              await page.evaluate(() => dispatchEvent(new PageTransitionEvent("pagehide", {persisted:true})));
              assert.equal(await field.isVisible(), false);
              await page.evaluate(() => dispatchEvent(new PageTransitionEvent("pageshow", {persisted:true})));
            } else if (mode === "switched-focus" || mode === "same-user") {
              await page.evaluate(() => dispatchEvent(new Event("focus")));
            } else if (mode === "switched-refresh") {
              await page.locator("[data-element=refresh]").click();
            } else {
              await page.locator("[data-element=add]").click();
            }
            if (mode === "same-user") {
              await field.waitFor({state: "visible"});
              assert.equal(await field.inputValue(), "Private draft");
              const old = await field.elementHandle();
              await page.locator("[data-element=refresh]").click();
              await old.waitForElementState("hidden");
              assert.equal(await field.inputValue(), "Private draft");
            } else {
              await page.locator("body[data-screen=away]").waitFor();
              assert.equal(await field.count(), 0);
              assert.doesNotMatch(await page.locator("body").innerText(), /Blue|Private draft|reader/);
              assert.deepEqual(await page.evaluate(() => window.appSession),
                {steps: [], state: {}, measures: {}, answers: []});
            }
            assert.equal(wrote, false);
            assert.equal(calls.filter(([method]) => method === "POST").length, mode === "logout" ? 2 : 1);
          } else {
            assert.deepEqual(calls.slice(1,3), [["GET", "/viewer/central", null], ["GET", "/books/abc", null]]);
            await page.locator("input[name=title]").fill("Test");
            await page.locator("button[data-element=add]").evaluate(button => {
              button.click();
              button.click();
            });
            assert.equal(await page.locator("body[data-steps='1']").getAttribute("data-screen"), "shelf");
            if (mode !== "forged-header") {
              assert.deepEqual(business()[2], ["POST", "/books/abc", '{"title":"Test"}']);
            }
            const reasons = {
              refused: /duplicate item/,
              lost: /outcome unknown/,
              "forged-header": /invalid request inputs/
            };
            if (reasons[mode]) {
              assert.match(await notice.innerText(), reasons[mode]);
            } else {
              assert.equal(await page.evaluate(() => window.appSession.steps[0].records[0].answer), null);
            }
            if (mode === "read-after-write") {
              assert.match(await notice.innerText(), /Update accepted. Could not read count/);
              assert.doesNotMatch(await notice.innerText(), /REDACT/);
              assert.equal(await page.locator("#app").getAttribute("data-unavailable"), "count");
              assert.equal(await page.evaluate(() => window.appSession.steps[0].records[0].accepted), true);
              wrote = false;
            }
            assert.equal(business().length, mode === "forged-header" ? 3 : 4);
            await Promise.all([
              page.waitForResponse(res => res.url() === home + "/books/abc" && res.request().method() === "GET"),
              page.locator("[data-element=refresh]").click()
            ]);
            assert.equal(await page.locator("[data-element=refused][hidden]").evaluate(node => node.hidden), true);
            assert.equal(calls.filter(([method]) => method === "POST").length, mode === "forged-header" ? 1 : 2);
            assert.equal(business().filter(([method]) => method === "GET").length, 3);
            assert.equal(await page.locator("#app").getAttribute("data-unavailable"), null);
          }
          assert.deepEqual(errors, []);
          await context.close();
          console.log("ok", mode);
        }

        async function main() {
          const browser = await chromium.launch();
          try {
            for (const mode of cases) await exercise(browser, mode);
          } finally {
            await browser.close();
          }
        }
        main().catch(error => {
          console.error(error);
          process.exitCode = 1;
        });
    """
}
