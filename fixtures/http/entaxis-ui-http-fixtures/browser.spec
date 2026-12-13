part entaxis-ui-http-fixtures;

/// Exercise the generated page on a synthetic origin. All network requests are intercepted.
/// Assertions own the expected requests, independently of the emitted route table.
fn http_fixture_browser() -> String {
    js! """
        const assert = require("node:assert/strict");
        const fs = require("node:fs");
        const { chromium } = require("playwright");
        const read = name => fs.readFileSync("build/http/" + name, "utf8");
        const home = "https://example.test";
        const cases = [
          "accepted", "lost", "refused", "anonymous", "expired", "invalid-reply",
          "query-denied", "forged-header", "traversal", "busy-refresh"
        ];

        async function exercise(browser, mode) {
          const page = await browser.newPage({serviceWorkers: "block"});
          page.setDefaultTimeout(5000);
          const calls = [];
          const errors = [];
          page.on("pageerror", error => errors.push(error.message));
          const model = JSON.parse(read("app.json"));
          const [list, add] = model.screens[0].elements;
          if (mode === "forged-header") add.input.principal = {from: "literal", value: "not-an-identity"};
          if (mode === "traversal") list.input.section = {from: "literal", value: ".."};
          await page.route("**/*", async route => {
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
            if (path.startsWith("/assets/")) return route.fulfill({contentType: "image/svg+xml", body: "<svg/>"});
            calls.push([req.method(), path, req.postData()]);
            if (req.headers().authorization) errors.push("credential header");
            if (path === "/session") {
              if (mode === "anonymous") return route.fulfill({status: 401, body: ""});
              return route.fulfill({json: {ok: true}});
            }
            if (path === "/books/abc" && req.method() === "GET") {
              if (mode === "expired") return route.fulfill({status: 401, body: ""});
              if (mode === "query-denied") return route.fulfill({status: 403, json: {reason: "read-denied"}});
              if (mode === "invalid-reply") return route.fulfill({status: 200, body: "invalid"});
              return route.fulfill({json: [{title: "Blue"}]});
            }
            if (path === "/books/abc" && req.method() === "POST") {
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
          const notice = page.locator("[data-element=refused]");
          if (mode === "anonymous" || mode === "expired") {
            assert.equal(await page.locator("body").getAttribute("data-screen"), "away");
            assert.equal(await page.locator("button").count(), 0);
            assert.equal(await page.evaluate(() => window.appSession.steps.length), 0);
            assert.equal(calls.length, mode === "expired" ? 2 : 1);
          } else if (["query-denied", "invalid-reply", "traversal"].includes(mode)) {
            const reasons = {
              "query-denied": /read denied/,
              "invalid-reply": /invalid JSON reply/,
              traversal: /invalid request inputs/
            };
            assert.match(await notice.innerText(), reasons[mode]);
            assert.equal(calls.length, mode === "traversal" ? 1 : 2);
          } else {
            assert.deepEqual(calls[1], ["GET", "/books/abc", null]);
            await page.locator("input[name=title]").fill("Test");
            await page.locator("button[data-element=add]").evaluate(button => {
              button.click();
              button.click();
            });
            assert.equal(await page.locator("body[data-steps='1']").getAttribute("data-screen"), "shelf");
            if (mode !== "forged-header") {
              assert.deepEqual(calls[2], ["POST", "/books/abc", '{"title":"Test"}']);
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
            assert.equal(calls.length, mode === "forged-header" ? 3 : 4);
            await Promise.all([
              page.waitForResponse(res => res.url() === home + "/books/abc" && res.request().method() === "GET"),
              page.locator("[data-element=refresh]").click()
            ]);
            assert.equal(await page.locator("[data-element=refused][hidden]").evaluate(node => node.hidden), true);
            assert.equal(calls.filter(([method]) => method === "POST").length, mode === "forged-header" ? 1 : 2);
            assert.equal(calls.filter(([method]) => method === "GET").length, 3);
          }
          assert.deepEqual(errors, []);
          await page.close();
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
