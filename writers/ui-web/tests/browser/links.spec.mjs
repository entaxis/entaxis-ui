// Links of an authored page (records/page-values-design.md §5.1, records/console-design.md D172): the
// synthetic pages of writers/fixtures/jsx/links, served by the test's own server (server.mjs) from
// tests/golden/links-page, which the cargo test holds the writer's output to byte for byte. The
// addresses are written into the pages when they are built, so a context with JavaScript disabled
// follows them: the link to an anchor goes to the element of the page it names; the link to a page of
// the site opens it one directory below the root, and its link back returns to the first page and
// its anchor; the link to a file names the file the build ships beside the pages, which the server
// answers; each external link stands in the cell of its issue's row of a table, in the model's order,
// shows the stored title of that issue as its text and holds the address the page's argument gives
// whole, with rel noopener and no target: no value of the model's records is part of an external
// address (D172). No external address is opened: the test requests nothing outside its own server.
// The pages call no API. The card of a chapter holds its number, its one link, its lead and its
// minutes; the test measures four cards at four widths in both modes, in both directions and with the
// text at twice its size. Their titles are a plain one, one long word, one in Arabic and one that holds
// markup, which is the default of the entry's parameter, since JSX text writes no such character. Each
// is also a screenshot in build/writers/ui-web/screenshots/.
import {mkdirSync, readFileSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {expect, test as base} from "playwright/test"
import {channels, luminance, ratio} from "./contrast.mjs"
import {start} from "./server.mjs"

const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))
const SHIPPED = new URL("../../../fixtures/jsx/links/files/issues.csv", import.meta.url)

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
  noScript: async ({browser, api}, use) => {
    const context = await browser.newContext({javaScriptEnabled: false})
    const page = await context.newPage()
    await page.goto(new URL("links/links.html", api.url).href)
    await use(page)
    await context.close()
  },
})

test.describe.configure({mode: "parallel"})

test("without JavaScript the link to an anchor goes to the element of the page it names", async ({noScript, api}) => {
  await expect(noScript).toHaveTitle("Links")
  const link = noScript.getByRole("link", {name: "The issues below"})
  await expect(link).toHaveAttribute("href", "#links.issues")
  await link.click()
  await expect(noScript).toHaveURL(new URL("links/links.html#links.issues", api.url).href)
  expect(await noScript.locator(":target").evaluateAll(targets => targets.map(target => target.id))).toEqual(["links.issues"])
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("without JavaScript the link to a page of the site opens it, and its link back returns to the anchor", async ({noScript, api}) => {
  await noScript.getByRole("link", {name: "About this page"}).click()
  await expect(noScript).toHaveURL(new URL("links/guide/about.html", api.url).href)
  await expect(noScript).toHaveTitle("About")
  await expect(noScript.getByRole("heading", {level: 1})).toHaveText("About")
  const back = noScript.getByRole("link", {name: "Back to the issues"})
  await expect(back).toHaveAttribute("href", "../links.html#links.issues")
  await back.click()
  await expect(noScript).toHaveURL(new URL("links/links.html#links.issues", api.url).href)
  await expect(noScript.getByRole("heading", {level: 1})).toHaveText("Links")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("without JavaScript the link to a file names the file the build ships beside the pages", async ({noScript, api}) => {
  const link = noScript.getByRole("link", {name: "The issues as a file"})
  await expect(link).toHaveAttribute("href", "files/issues.csv")
  const address = await link.evaluate(a => a.href)
  expect(address).toBe(new URL("links/files/issues.csv", api.url).href)
  const answer = await noScript.request.get(address)
  expect(answer.status()).toBe(200)
  expect(await answer.text()).toBe(readFileSync(SHIPPED, "utf8"))
})

test("without JavaScript each external link stands in the row of its issue and holds the address of the page's argument, with rel noopener and no target", async ({noScript, api}) => {
  const issues = [
    ["collections", "Collections in a type", "https://example.org/issues"],
    ["loops", "Loops over a list", "https://example.org/issues"],
  ]
  const table = noScript.getByRole("table", {name: "Issues"})
  await expect(table.getByRole("columnheader")).toHaveText(["Issue", "Title"])
  const links = table.getByRole("link")
  await expect(links).toHaveText(issues.map(([, title]) => title))
  expect(await links.evaluateAll(all => all.map(a => [a.closest("tr").cells[0].textContent, a.textContent, a.getAttribute("href"), a.getAttribute("rel"), a.getAttribute("target")])))
    .toEqual(issues.map(([id, title, address]) => [id, title, address, "noopener", null]))
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

const CHAPTERS = [
  ["01", "What a link names", "The text of a link says what it opens, so that a reader can decide before the page changes.", "4 min read"],
  ["02", "AnUnbrokenChapterNameWithNoSpacesOrHyphensToAllowAnyOrdinaryLineBreaksAtAll", "A name without a place to break it.", "1 min read"],
  ["03", "فهم مساحة الحالات وكيفية استكشاف كل انتقال ممكن والتحقق من نتائج العمليات المختلفة", "A name in a script that runs from right to left.", "2 min read"],
  ["04", "<img src=x onerror=alert(1)> & 'chapter'", "A name that holds markup.", "1 min read"],
]

/** A card as Chromium lays it out: its box, its ground and its texts in reading order, each with its ink, its size and the box of its lines. */
const laidOut = card => card.evaluate(el => {
  const box = ({left, top, right, bottom}) => ({left, top, right, bottom})
  return {
    ...box(el.getBoundingClientRect()),
    ground: getComputedStyle(el).backgroundColor,
    texts: [...el.children].map(child => {
      const lines = document.createRange()
      lines.selectNodeContents(child)
      const {color, fontSize} = getComputedStyle(child)
      return {text: child.textContent, ink: color, size: parseFloat(fontSize), ...box(lines.getBoundingClientRect())}
    }),
  }
})

for (const scheme of ["light", "dark"]) {
  for (const width of [320, 375, 768, 1280]) {
    test(`at ${width} px in the ${scheme} mode a chapter's card shows its four texts and its one link whole, in both directions and at twice the text size`, async ({browser, api}) => {
      const context = await browser.newContext({colorScheme: scheme, viewport: {width, height: 900}})
      const page = await context.newPage()
      const dialogs = []
      page.on("dialog", dialog => {
        dialogs.push(dialog.message())
        return dialog.dismiss()
      })
      await page.goto(new URL("links/links.html", api.url).href)
      const cards = page.getByRole("list", {name: "Chapters", exact: true}).getByRole("listitem").locator(".kit-card")
      await expect(cards).toHaveCount(CHAPTERS.length)
      const links = cards.getByRole("link")
      await expect(links).toHaveCount(CHAPTERS.length)
      for (const [at, texts] of CHAPTERS.entries()) await expect(cards.nth(at).getByRole("link")).toHaveAccessibleName(texts[1])
      const sizes = (await laidOut(cards.first())).texts.map(t => t.size)

      for (const direction of ["ltr", "rtl"]) {
        for (const scale of [1, 2]) {
          await page.evaluate(([dir, times]) => {
            document.documentElement.dir = dir
            document.documentElement.style.fontSize = `${times * 100}%`
          }, [direction, scale])
          const where = `${direction}, text at ${scale}`
          const boxes = []
          for (const [at, texts] of CHAPTERS.entries()) {
            const card = await laidOut(cards.nth(at))
            boxes.push(card)
            expect(card.texts.map(t => t.text)).toEqual(texts)
            const ground = channels(card.ground)
            expect(luminance(ground) > 0.5, `the ground ${card.ground}`).toBe(scheme === "light")
            let below = card.top
            for (const [i, t] of card.texts.entries()) {
              expect(t.size, `${where}: the size of ${t.text}`).toBeCloseTo(sizes[i] * scale, 1)
              expect(ratio(channels(t.ink), ground), `${where}: the contrast of ${t.text}`).toBeGreaterThanOrEqual(4.5)
              expect(t.right - t.left, `${where}: the width of ${t.text}`).toBeGreaterThan(0)
              expect(t.left, `${where}: the left edge of ${t.text}`).toBeGreaterThanOrEqual(card.left)
              expect(t.right, `${where}: the right edge of ${t.text}`).toBeLessThanOrEqual(card.right)
              expect(t.top, `${where}: the top of ${t.text}`).toBeGreaterThanOrEqual(below)
              below = t.bottom
            }
            expect(below, `${where}: the lower edge of card ${texts[0]}`).toBeLessThanOrEqual(card.bottom)
            expect(card.left, where).toBeGreaterThanOrEqual(0)
            expect(card.right, where).toBeLessThanOrEqual(width)
          }
          // The first two cards stand side by side where the width holds both, else one below the other.
          const [first, second] = direction === "ltr" ? boxes : [boxes[1], boxes[0]]
          if (width === 1280) expect(second.left, where).toBeGreaterThan(first.right)
          else expect(boxes[1].top, where).toBeGreaterThan(boxes[0].bottom)
          expect(await page.evaluate(() => document.documentElement.scrollWidth), `${where}: the width of the page`).toBeLessThanOrEqual(width)
          mkdirSync(SHOTS, {recursive: true})
          await page.screenshot({path: `${SHOTS}chapters-${width}-${scheme}-${direction}-${scale}.png`, fullPage: true})
        }
      }

      // By keyboard the links follow in reading order, the one in focus ringed; Enter opens its page.
      await page.getByRole("link", {name: "Loops over a list"}).focus()
      for (const at of CHAPTERS.keys()) {
        await page.keyboard.press("Tab")
        await expect(links.nth(at)).toBeFocused()
        expect(await links.nth(at).evaluate(el => [getComputedStyle(el).outlineStyle, getComputedStyle(el).outlineWidth])).toEqual(["solid", "2px"])
      }
      await links.first().press("Enter")
      await expect(page).toHaveURL(new URL("links/guide/about.html", api.url).href)
      expect(dialogs).toEqual([])
      await context.close()
    })
  }
}
