// The accessibility scan (records/console-design.md D233): axe-core reads every page below tests/golden with its rules for
// WCAG 2.2, levels A and AA, at the width of a phone and of a desk, in the light and the dark look. The pages are the files
// of the directory, so a new one is read without an entry anywhere, and a page that does not load is red under its own name.
// A page is read as its server gives it (server.mjs): one with an address there with the answers of the fixtures, any other
// one with no answer to its calls. What axe cannot decide stands in UNDECIDED with its page and its count.
import {readFileSync, readdirSync} from "node:fs"
import {test as base, expect} from "playwright/test"
import {start} from "./server.mjs"

const AXE = readFileSync(new URL("node_modules/axe-core/axe.min.js", import.meta.url), "utf8")
const PAGES = readdirSync(new URL("../golden/", import.meta.url), {recursive: true}).filter(f => f.endsWith(".html")).sort()
const LEVELS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
const LOOKS = [360, 1280].flatMap(width => ["light", "dark"].map(colorScheme => ({width, colorScheme})))

// The elements of a page that a rule can neither pass nor fail, the same number in each look. Contrast: the text stands over
// a drawing or a gradient, is covered by another element, is a single character, or is the transparent text of the editor
// over its colored copy. The tokens' contrasts are held by tests/tokens.rs and marks.spec.mjs. A page with another number is red, with
// a smaller one too, so the list says what is there.
const UNDECIDED = {
  "brand-console/index.html": {"color-contrast": 11},
  "console-kinds-v2/index.html": {"color-contrast": 11},
  "console-kinds/index.html": {"color-contrast": 11},
  "editor-page/editor.html": {"color-contrast": 1},
  "gauges-page/gauges.html": {"color-contrast": 2},
  "hub-page/hub.html": {"color-contrast": 2},
  "machine-page/machines.html": {"color-contrast": 12},
  "marks-page/marks.html": {"color-contrast": 16},
  "past-page/past.html": {"color-contrast": 12},
  "rings-page/rings.html": {"color-contrast": 4},
  "todo-docker-v2/index.html": {"color-contrast": 10},
  "todo-docker/index.html": {"color-contrast": 10},
}

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

test.describe.configure({mode: "parallel", timeout: 60_000})

/** The findings of the page `path` in one look, each a rule with its elements, and the number of undecided elements by
    their rule. `edit` changes the page's HTML before the browser reads it. */
async function scan(browser, api, path, {width, colorScheme}, edit = null) {
  const context = await browser.newContext({viewport: {width, height: 900}, colorScheme})
  try {
    const page = await context.newPage()
    if (edit) {
      await page.route("**/*.html", async route => {
        const response = await route.fetch()
        const html = await response.text()
        expect(edit(html), "the edit changes the page").not.toBe(html)
        await route.fulfill({response, body: edit(html)})
      })
    }
    // The clock stands until the page is at rest: each request has its answer, and the HTML stays as it is. A page that asks
    // again and again comes to rest so. `networkidle` never comes for run-page/mirror.html: Chromium reports no end of the
    // request for the program it compiles from the stream.
    await page.clock.pauseAt(Date.now())
    const open = new Set()
    page.on("request", r => open.add(r))
    page.on("response", r => open.delete(r.request()))
    page.on("requestfailed", r => open.delete(r))
    const response = await page.goto(new URL(`golden/${path}`, api.url).href)
    expect(response.ok(), `${path} answers ${response.status()}`).toBe(true)
    let html
    await expect.poll(async () => {
      const last = html
      html = await page.content()
      return open.size === 0 && html === last
    }, {message: `${path} comes to rest`, intervals: [500], timeout: 20_000}).toBe(true)
    await page.clock.resume()
    await page.evaluate(AXE)
    return await page.evaluate(async values => {
      const {violations, incomplete} = await window.axe.run(document, {runOnly: {type: "tag", values}})
      return {
        findings: violations.flatMap(v => v.nodes.map(n => `${v.id}: ${n.target.join(" ")}: ${v.help}`)),
        undecided: Object.fromEntries(incomplete.map(v => [v.id, v.nodes.length])),
      }
    }, LEVELS)
  } finally {
    await context.close()
  }
}

for (const path of PAGES) {
  test(`${path} breaks no rule of WCAG 2.2 A and AA that axe reads`, async ({browser, api}) => {
    for (const look of LOOKS) {
      const at = `${path} at ${look.width} px, ${look.colorScheme}`
      const {findings, undecided} = await scan(browser, api, path, look)
      expect(findings, at).toEqual([])
      expect(undecided, `${at}: what axe cannot decide`).toEqual(UNDECIDED[path] ?? {})
    }
  })
}

test("each page with undecided elements is a page of tests/golden", () => {
  expect(Object.keys(UNDECIDED).filter(path => !PAGES.includes(path))).toEqual([])
})

for (const [what, path, rule, edit] of [
  ["its language", "machine-page/machines.html", "html-has-lang", html => html.replace(/<html lang="[^"]*">/, "<html>")],
  ["the name of its drawing", "machine-page/machines.html", "svg-img-alt", html => html.replace(/<svg aria-labelledby="[^"]*"/, "<svg")],
  ["the name of its button", "recorded-page/recorded.html", "button-name", html => html.replace(/(<button[^>]*>)[^<]*(?=<\/button>)/, "$1")],
]) {
  test(`a page without ${what} is a finding`, async ({browser, api}) => {
    const {findings} = await scan(browser, api, path, LOOKS[0], edit)
    expect(findings).toHaveLength(1)
    expect(findings[0]).toContain(`${rule}: `)
  })
}
