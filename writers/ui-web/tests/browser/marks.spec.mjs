// The marks of an edge's state in a browser (records/console-design.md D168), over the synthetic
// marks page of writers/fixtures/jsx/marks, which the writer drew and marked when it built it, in
// the mode its reader prefers: a guard that cannot be decided is dashed in the ink, its labels in
// italics, and named so; a guard that failed is in the error's tone and named so; the legend lists
// the marks in use, each with a sample of its look. In both modes every line and label of a mark
// stands at 3:1 or more against the well it is drawn in, measured from the colors Chromium
// computes. Each mode is also written as a screenshot to build/writers/ui-web/screenshots/.
import {mkdirSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {expect, test} from "playwright/test"
import {start} from "./server.mjs"

const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))

/** The channels of a computed color, `rgb(9, 15, 26)` or `rgb(9 15 26)` alike. */
const channels = color => (color.match(/[0-9.]+/g) ?? []).slice(0, 3).map(Number)

/** The relative luminance of an sRGB color (WCAG 2.2). */
function luminance([r, g, b]) {
  const linear = c => {
    const s = c / 255
    return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
  }
  return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)
}

/** The contrast ratio of two colors, from 1 to 21. */
function ratio(a, b) {
  const [la, lb] = [luminance(a), luminance(b)]
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05)
}

const style = (locator, property) => locator.evaluate((el, p) => getComputedStyle(el)[p], property)

for (const scheme of ["dark", "light"]) {
  test(`undecided and failing guards are drawn apart from enabled ones, named and listed, at 3:1 in the ${scheme} mode`, async ({browser}) => {
    const api = await start()
    const context = await browser.newContext({colorScheme: scheme, viewport: {width: 1280, height: 900}})
    const page = await context.newPage()
    const errors = []
    page.on("pageerror", e => errors.push(e.message))
    await page.goto(api.url + "marks/marks.html")

    const graph = page.getByRole("group", {name: "Task", exact: true})
    await expect(graph).toBeVisible()
    const edge = transitions => graph.locator(`[data-transitions="${transitions}"]`)
    const loop = edge("1 2 3 4 5 6 7")
    const gone = edge("10")

    // Each edge's accessible name says its state.
    await expect(loop).toHaveAttribute("aria-label", "Active to Active: rename, note, tag, untag, assign, schedule, estimate, may be enabled")
    await expect(gone).toHaveAttribute("aria-label", "Active to Deleted: delete, guard failed")
    await expect(edge("11")).toHaveAttribute("aria-label", "Done to Deleted: delete")
    await expect(loop).toHaveClass("ui-edge ui-maybe")
    await expect(gone).toHaveClass("ui-edge ui-failing")

    // The look, from the tokens: undecided dashed in the ink with italic labels, failing in the
    // error's tone, an unmarked edge solid in the muted ink.
    const token = name => page.evaluate(n => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${n}`).trim(), name)
    const [ink, error, muted] = [channels(await token("ink")), channels(await token("error")), channels(await token("muted"))]
    expect(channels(await style(loop.locator("path"), "stroke"))).toEqual(ink)
    expect(await style(loop.locator("path"), "strokeDasharray")).not.toBe("none")
    expect(channels(await style(loop.locator("text"), "fill"))).toEqual(ink)
    expect(await style(loop.locator("text"), "fontStyle")).toBe("italic")
    expect(channels(await style(gone.locator("path"), "stroke"))).toEqual(error)
    expect(await style(gone.locator("path"), "strokeDasharray")).toBe("none")
    expect(channels(await style(gone.locator("text"), "fill"))).toEqual(error)
    expect(channels(await style(edge("11").locator("path"), "stroke"))).toEqual(muted)
    expect(await style(edge("11").locator("text"), "fontStyle")).toBe("normal")

    // Every line and label of a mark against the well's ground.
    const ground = channels(await style(graph, "backgroundColor"))
    const measured = {}
    for (const [name, locator, property] of [
      ["maybe line", loop.locator("path"), "stroke"],
      ["maybe label", loop.locator("text"), "fill"],
      ["failing line", gone.locator("path"), "stroke"],
      ["failing label", gone.locator("text"), "fill"],
      ["legend text", graph.locator(".ui-graph-legend"), "color"],
    ]) {
      measured[name] = Number(ratio(channels(await style(locator, property)), ground).toFixed(2))
      expect(measured[name], `${name} in the ${scheme} mode`).toBeGreaterThanOrEqual(3)
    }
    console.log(`contrast against the well (${scheme}): ${JSON.stringify(measured)}`)

    // The legend lists the marks in use, each with its sample: no enabled transition is known.
    const legend = graph.locator(".ui-graph-legend")
    await expect(legend).toBeVisible()
    await expect(legend.locator("li:visible")).toHaveText(["current state", "last step", "may be enabled", "guard failed"])
    await expect(legend.locator("[data-mark=enabled]")).toHaveCount(0)
    const sample = mark => legend.locator(`[data-mark="${mark}"] > .ui-key-sample`)
    expect(await style(sample("maybe"), "borderBottomStyle")).toBe("dashed")
    expect(channels(await style(sample("maybe"), "borderBottomColor"))).toEqual(ink)
    expect(await style(sample("failing"), "borderBottomStyle")).toBe("solid")
    expect(channels(await style(sample("failing"), "borderBottomColor"))).toEqual(error)
    expect(channels(await style(sample("current"), "backgroundColor"))).toEqual(channels(await token("accent")))
    for (const mark of ["current", "taken", "maybe", "failing"]) {
      const box = await sample(mark).boundingBox()
      expect(box.width, `the sample of ${mark}`).toBeGreaterThan(0)
    }

    mkdirSync(SHOTS, {recursive: true})
    await graph.screenshot({path: `${SHOTS}graph-marks-${scheme}.png`})
    expect(errors).toEqual([])
    await context.close()
    await api.close()
  })
}
