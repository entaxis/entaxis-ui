// The code editor in a browser (records/console-design.md D105 to D109): the synthetic editor page
// of writers/fixtures/jsx/editor as the writer wrote it (tests/golden/editor-page), with the
// console's app.css and the runtime, served by routes of the case's own browser context, which
// answer GET _/editor/check with the check the case sets and take POST _/editor/source. The page
// clock is installed, so a poll happens when the case runs the clock. Each case reads the texts it
// expects from the page's live program (D83), never holding a message of its own. The look is
// written as screenshots for review, in both modes, at several font sizes and zoom levels, and the
// overlay's text, made visible, is held to cover the textarea's text pixel for pixel.
import {mkdirSync, readFileSync, writeFileSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {expect, test as base} from "playwright/test"

const ORIGIN = "http://editor.test/"
const FILES = {
  "/editor.html": ["text/html; charset=utf-8", new URL("../golden/editor-page/editor.html", import.meta.url)],
  "/app.css": ["text/css; charset=utf-8", new URL("../golden/console-kinds/app.css", import.meta.url)],
  "/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
}
const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))

/** The routes of the page in `context`: its files, the check `svc.check` and the posts, which `svc.posted` keeps. */
async function serve(context, svc) {
  await context.route(`${ORIGIN}**`, async route => {
    const request = route.request()
    const {pathname} = new URL(request.url())
    const file = FILES[pathname]
    if (request.method() === "GET" && file) {
      return route.fulfill({status: 200, contentType: file[0], body: readFileSync(file[1])})
    }
    if (request.method() === "GET" && pathname === "/_/editor/check") {
      return route.fulfill({status: 200, contentType: "application/json", body: JSON.stringify(svc.check)})
    }
    if (request.method() === "POST" && pathname === "/_/editor/source") {
      svc.posted.push(request.postData())
      if (svc.afterPost) svc.check = svc.afterPost
      return route.fulfill({status: 200, contentType: "application/json", body: JSON.stringify({revision: svc.posted.length})})
    }
    return route.fulfill({status: 404, contentType: "text/plain", body: "404 page not found\n"})
  })
}

const test = base.extend({
  svc: async ({}, use) => use({check: {markers: [], findings: []}, posted: [], afterPost: null}),
  editor: async ({browser, svc}, use) => {
    const context = await browser.newContext({viewport: {width: 1100, height: 900}})
    await serve(context, svc)
    const page = await context.newPage()
    await page.clock.install()
    await page.goto(`${ORIGIN}editor.html`)
    await expect(page.getByRole("textbox", {name: "Source"})).toBeVisible()
    await use(page)
    await context.close()
  },
})

test.describe.configure({mode: "parallel"})

/** A marker as the check answers it: a range from line and column to line and column, both from 1. */
const marker = ([fl, fc], [tl, tc], severity, message) => ({from: {line: fl, column: fc}, to: {line: tl, column: tc}, severity, message})

/** The parts of the editor `id` (source or notes). */
function parts(page, id) {
  const root = page.locator(`[id="editor.live.form.${id}"]`)
  return {
    root,
    input: root.locator('[data-editor="input"]'),
    overlay: root.locator('[data-editor="overlay"]'),
    numbers: root.locator('[data-editor="numbers"]'),
    list: root.locator('[data-editor="list"]'),
    marks: severity => root.locator(`[data-editor="overlay"] mark[data-severity="${severity}"]`),
  }
}

const program = async page => JSON.parse(await page.locator("#ui-live").textContent())

/** The messages of the code editor whose Tab key indents (`tab`), as the page's live program holds them. */
async function editorMessages(page, tab) {
  return (await program(page)).bindings.find(b => b.editor && b.editor.tab === tab).messages
}

/** The parts of a message, each a text or a placeholder {ph}, filled with `values`. */
function said(parts, values = {}) {
  return parts.map(p => {
    if (typeof p === "string") return p
    if (!Object.hasOwn(values, p.ph)) throw new Error(`no value for the placeholder {${p.ph}}`)
    return String(values[p.ph])
  }).join("")
}

/** A marker's text in the list: the IR's message `marker` with its severity's name and its start. */
function markerText(messages, m) {
  const severity = said(messages[m.severity.toLowerCase()])
  return said(messages.marker, {severity, line: m.from.line, column: m.from.column, message: m.message})
}

/** The textarea's state: its text, its selection, its scroll position and whether it has the focus. */
const state = input => input.evaluate(el => ({
  value: el.value, start: el.selectionStart, end: el.selectionEnd, top: el.scrollTop, left: el.scrollLeft,
  focused: document.activeElement === el,
}))

/** The overlay's lines as their texts, and whether each lies on the textarea's line and its number. */
const drawn = root => root.evaluate(el => {
  const input = el.querySelector('[data-editor="input"]')
  const lines = [...el.querySelector('[data-editor="overlay"]').children]
  const numbers = [...el.querySelector('[data-editor="numbers"]').children]
  return {
    texts: lines.map(l => l.textContent),
    numbers: numbers.map(n => n.textContent),
    onTheirNumbers: lines.every((l, i) => Math.abs(l.getBoundingClientRect().top - numbers[i].getBoundingClientRect().top) < 0.5),
    lines: input.value.split("\n"),
  }
})

const SOURCE = "type Ticket {\n    title : Txt\n    owner : Text\n}"

test("typing keeps the markers where they are while the data does not change", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  await source.input.fill(SOURCE)
  svc.check.markers = [marker([2, 13], [2, 16], "Error", "unknown type Txt"), marker([1, 6], [1, 12], "Warning", "no state")]
  await page.clock.runFor(2000)
  await expect(source.marks("error")).toHaveText(["Txt"])
  await expect(source.marks("warning")).toHaveText(["Ticket"])
  let shown = await drawn(source.root)
  expect(shown.texts).toEqual(shown.lines)
  expect(shown.numbers).toEqual(["1", "2", "3", "4"])
  expect(shown.onTheirNumbers).toBe(true)
  const icons = source.root.locator('[data-editor="numbers"] [data-editor="icon"]')
  expect(await icons.evaluateAll(els => els.map(e => e.getAttribute("data-severity")))).toEqual(["warning", "error", null, null])

  // Typing after a marker leaves it on its characters; typing before it leaves it on its columns,
  // which now hold other characters; a new line adds a line and its number. No poll changes them
  // while the check is the same.
  await source.input.press("Control+End")
  await page.keyboard.type("\n// done")
  await expect(source.marks("error")).toHaveText(["Txt"])
  await source.input.evaluate(el => el.setSelectionRange(18, 18))
  await page.keyboard.type("ab")
  await expect(source.marks("error")).toHaveText([": T"])
  await expect(source.marks("warning")).toHaveText(["Ticket"])
  const typed = await state(source.input)
  expect(typed.value).toBe("type Ticket {\n    abtitle : Txt\n    owner : Text\n}\n// done")
  await page.clock.runFor(4000)
  await expect(source.marks("error")).toHaveText([": T"])
  expect(await state(source.input)).toEqual(typed)
  shown = await drawn(source.root)
  expect(shown.texts).toEqual(shown.lines)
  expect(shown.numbers).toEqual(["1", "2", "3", "4", "5"])
  expect(shown.onTheirNumbers).toBe(true)
  await expect(source.list.getByRole("button")).toHaveCount(2)
})

test("new markers redraw the overlay, the gutter and the list without losing the draft, the caret or the scroll position", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  const notes = parts(page, "notes")
  const text = Array.from({length: 60}, (_, i) => `line ${i + 1} holds some text`).join("\n")
  await source.input.fill(text)
  await notes.input.fill("a note\nanother note")
  svc.check.markers = [marker([25, 6], [25, 8], "Error", "first")]
  await page.clock.runFor(2000)
  await expect(source.marks("error")).toHaveText(["25"])
  // The caret in line 20 and the textarea scrolled, then new markers arrive.
  await source.input.evaluate(el => {
    el.focus()
    const at = el.value.indexOf("line 20") + 2
    el.setSelectionRange(at, at + 3)
    el.scrollTop = 300
  })
  const before = await state(source.input)
  expect(before.top).toBe(300)
  expect(before.focused).toBe(true)
  svc.check = {
    markers: [marker([40, 1], [41, 5], "Warning", "second"), marker([10, 9], [10, 30], "Note", "third")],
    findings: [{code: "w1", from: {line: 2, column: 1}, to: {line: 2, column: 8}, severity: "Warning", message: "a finding"}],
  }
  await page.clock.runFor(2000)
  await expect(source.marks("error")).toHaveCount(0)
  await expect(source.marks("warning")).toHaveText(["line 40 holds some text", "", "line"])
  await expect(source.marks("note")).toHaveText(["holds some text", ""])
  await expect(notes.marks("warning")).toHaveText(["another"])
  expect(await state(source.input)).toEqual(before)
  const scrolled = await source.root.evaluate(el => ({
    overlay: el.querySelector('[data-editor="overlay"]').scrollTop,
    numbers: el.querySelector('[data-editor="numbers"]').scrollTop,
  }))
  expect(scrolled).toEqual({overlay: 300, numbers: 300})
  const messages = await editorMessages(page, true)
  await expect(source.list.getByRole("button")).toHaveText(svc.check.markers.map(m => markerText(messages, m)))
  // The scroll position follows the textarea's as the person scrolls.
  await source.input.evaluate(el => { el.scrollTop = 120 })
  await expect.poll(() => source.overlay.evaluate(el => el.scrollTop)).toBe(120)
  await expect.poll(() => source.numbers.evaluate(el => el.scrollTop)).toBe(120)
})

test("the list of the markers is reached by keyboard, each moving the caret to its range, and describes the textarea", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  const notes = parts(page, "notes")
  const text = Array.from({length: 40}, (_, i) => `entry ${i + 1} : Text`).join("\n")
  await source.input.fill(text)
  const markers = [
    marker([3, 1], [3, 6], "Error", "unknown entry"),
    marker([18, 7], [18, 9], "Warning", "unused entry"),
    marker([35, 12], [35, 99], "Note", "a note past the line's end"),
  ]
  svc.check.markers = markers
  await page.clock.runFor(2000)
  const messages = await editorMessages(page, true)
  const buttons = markers.map(m => source.list.getByRole("button", {name: markerText(messages, m), exact: true}))
  await expect(buttons[2]).toBeVisible()
  await expect(source.root.getByRole("group", {name: said(messages.heading), exact: true})).toBeVisible()
  for (const m of markers) await expect(source.input).toHaveAccessibleDescription(new RegExp(markerText(messages, m).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")))

  // Tab indents in the source; Escape, then Tab, moves on to the first marker, Tab to the next.
  await source.input.focus()
  await source.input.evaluate(el => el.setSelectionRange(0, 0))
  await page.keyboard.press("Escape")
  await page.keyboard.press("Tab")
  await expect(buttons[0]).toBeFocused()
  await page.keyboard.press("Tab")
  await expect(buttons[1]).toBeFocused()
  await page.keyboard.press("Enter")
  await expect(source.input).toBeFocused()
  const lineStart = l => text.split("\n").slice(0, l - 1).join("\n").length + 1
  let now = await state(source.input)
  expect([now.start, now.end]).toEqual([lineStart(18) + 6, lineStart(18) + 8])
  expect(now.value.slice(now.start, now.end)).toBe("18")
  // The third, past its line's end, selects up to that end, scrolled into view.
  await page.keyboard.press("Escape")
  await page.keyboard.press("Tab")
  await expect(buttons[0]).toBeFocused()
  await page.keyboard.press("Tab")
  await page.keyboard.press("Tab")
  await expect(buttons[2]).toBeFocused()
  await page.keyboard.press("Space")
  await expect(source.input).toBeFocused()
  now = await state(source.input)
  expect([now.start, now.end]).toEqual([lineStart(35) + 11, lineStart(36) - 1])
  const view = await source.input.evaluate(el => ({top: el.scrollTop, height: el.clientHeight, line: parseFloat(getComputedStyle(el).lineHeight)}))
  expect(view.top).toBeGreaterThan(0)
  expect(34 * view.line - view.top).toBeGreaterThanOrEqual(0)
  expect(35 * view.line - view.top).toBeLessThanOrEqual(view.height)
  // Shift and Tab moves back from a marker to the textarea.
  await buttons[0].focus()
  await page.keyboard.press("Shift+Tab")
  await expect(source.input).toBeFocused()

  // Tab inserts spaces to the next multiple of four columns where the author opts in.
  await source.input.evaluate(el => el.setSelectionRange(2, 2))
  await page.keyboard.press("Tab")
  now = await state(source.input)
  expect(now.value.split("\n")[0]).toBe("en  try 1 : Text")
  expect([now.start, now.end]).toEqual([4, 4])
  await expect(source.overlay.locator(".ui-editor-line").first()).toHaveText("en  try 1 : Text")
  // In the notes, where the author does not, Tab moves the focus on: the notes have no markers, so
  // to the form's button.
  await notes.input.focus()
  await page.keyboard.press("Tab")
  await expect(page.getByRole("button", {name: "Save and check"})).toBeFocused()
  expect(await notes.input.inputValue()).toBe("")
})

test("the form posts each editor's draft as its text, and the check that follows redraws the markers over the kept draft", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  const notes = parts(page, "notes")
  const sourceText = "type Größe {\n\tname : Text\n}\n😀 変数\n"
  const notesText = "名前 holds 👍🏽 and a tab:\there"
  await source.input.fill(sourceText)
  await notes.input.fill(notesText)
  svc.afterPost = {
    markers: [marker([4, 3], [4, 5], "Error", "unknown name 変数")],
    findings: [{code: "w2", from: {line: 1, column: 10}, to: {line: 1, column: 11}, severity: "Error", message: "an emoji"}],
  }
  await page.getByRole("button", {name: "Save and check"}).click()
  await expect.poll(() => svc.posted.length).toBe(1)
  expect(svc.posted[0]).toBe(JSON.stringify({
    args: {source: {kind: "text", value: sourceText}, notes: {kind: "text", value: notesText}},
  }))
  // The check after the submission marks the code points the markers name.
  await expect(source.marks("error")).toHaveText(["変数"])
  await expect(notes.marks("error")).toHaveText(["👍🏽"])
  expect(await source.input.inputValue()).toBe(sourceText)
  expect(await notes.input.inputValue()).toBe(notesText)
  // An empty draft is posted as the empty text.
  await source.input.fill("")
  await page.getByRole("button", {name: "Save and check"}).click()
  await expect.poll(() => svc.posted.length).toBe(2)
  expect(JSON.parse(svc.posted[1]).args.source).toEqual({kind: "text", value: ""})
})

test("a check that breaks a marker's shape fails the read by name and keeps the markers shown", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  await source.input.fill("one\ntwo")
  svc.check.markers = [marker([2, 1], [2, 4], "Error", "bad")]
  await page.clock.runFor(2000)
  await expect(source.marks("error")).toHaveText(["two"])
  svc.check.markers = [marker([2, 4], [2, 1], "Error", "backwards")]
  await page.clock.runFor(2000)
  const query = (await program(page)).bindings.find(b => b.query && b.messages).messages
  await expect(page.getByRole("status")).toHaveText(new RegExp(said(query.answer, {detail: "marker 1: its range ends before it starts"}).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")))
  await expect(source.marks("error")).toHaveText(["two"])
  expect(await source.input.inputValue()).toBe("one\ntwo")
})

// The look: an editor of mixed text (ASCII, a tab, CJK, emoji) with markers of each severity, over
// one line, over lines, past a line's end and below the text.
const LOOK_SOURCE = [
  "type Ticket {",
  "\ttitle : Txt",
  "    名前 : Text = \"変数\"",
  "    mood : 😀 | 👍🏽",
  "    owner : Text",
  "}",
  "",
  "machine Ticket {",
  "    Open -> Closed on close",
  "}",
].join("\n")
const LOOK_CHECK = {
  markers: [
    marker([2, 10], [2, 13], "Error", "unknown type Txt"),
    marker([3, 5], [3, 7], "Warning", "a name outside ASCII"),
    marker([4, 12], [4, 18], "Error", "no such members"),
    marker([5, 13], [5, 30], "Note", "a field past its line's end"),
    marker([8, 9], [9, 9], "Warning", "a range over two lines"),
    marker([12, 1], [12, 2], "Error", "below the last line"),
  ],
  findings: [{code: "w1", from: {line: 1, column: 1}, to: {line: 1, column: 5}, severity: "Warning", message: "a draft"}],
}

/** A page of the look in `scheme`, at the device scale `scale`, the editor filled and checked. */
async function lookPage(browser, scheme, scale) {
  const svc = {check: LOOK_CHECK, posted: [], afterPost: null}
  const context = await browser.newContext({colorScheme: scheme, deviceScaleFactor: scale, viewport: {width: 900, height: 1000}})
  await serve(context, svc)
  const page = await context.newPage()
  await page.goto(`${ORIGIN}editor.html`)
  const source = parts(page, "source")
  const notes = parts(page, "notes")
  await source.input.fill(LOOK_SOURCE)
  await notes.input.fill("Done: the title, the names.\nOpen: the moods.")
  await expect(source.marks("error")).toHaveCount(3)
  return {context, page, source}
}

/**
 * How far apart two screenshots of one size are, decoded in the page `page`: `same`, the sum of the
 * differences of their pixels' channels where they lie, and `shifted`, the least such sum with the
 * second shifted by one device pixel left, right, up or down. Two images of one text drawn in one
 * place differ only in anti-aliasing, far less than when shifted.
 */
function alignment(page, a, b) {
  return page.evaluate(async ([a, b]) => {
    const pixels = async base64 => {
      const bitmap = await createImageBitmap(await (await fetch(`data:image/png;base64,${base64}`)).blob())
      const canvas = new OffscreenCanvas(bitmap.width, bitmap.height)
      const context = canvas.getContext("2d")
      context.drawImage(bitmap, 0, 0)
      return {width: bitmap.width, height: bitmap.height, data: context.getImageData(0, 0, bitmap.width, bitmap.height).data}
    }
    const [first, second] = [await pixels(a), await pixels(b)]
    if (first.width !== second.width || first.height !== second.height) return {same: Infinity, shifted: 0}
    const {width, height} = first
    const cost = (dx, dy) => {
      let sum = 0
      for (let y = 1; y < height - 1; y++) {
        for (let x = 1; x < width - 1; x++) {
          const i = (y * width + x) * 4
          const j = ((y + dy) * width + x + dx) * 4
          for (let k = 0; k < 3; k++) sum += Math.abs(first.data[i + k] - second.data[j + k])
        }
      }
      return sum
    }
    return {same: cost(0, 0), shifted: Math.min(cost(1, 0), cost(-1, 0), cost(0, 1), cost(0, -1))}
  }, [a.toString("base64"), b.toString("base64")])
}

/** Shows the overlay's text in place of the textarea's (`overlay`), or the textarea's alone. */
const ALIGN = {
  textarea: ".ui-editor-overlay { visibility: hidden !important } .ui-editor-input { caret-color: transparent !important }",
  overlay: ".ui-editor-overlay { color: var(--ui-code-ink) !important } .ui-editor-mark { background: none !important; text-decoration: none !important; color: inherit !important } .ui-editor-input { color: transparent !important; caret-color: transparent !important }",
}

for (const scheme of ["dark", "light"]) {
  test(`the editor in the ${scheme} mode takes its look from the tokens and is written as a screenshot`, async ({browser}) => {
    const {context, page, source} = await lookPage(browser, scheme, 1)
    const token = name => page.evaluate(n => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${n}`).trim(), name)
    const computed = (locator, property) => locator.evaluate((el, p) => getComputedStyle(el)[p], property)
    const rgb = text => (text.match(/[0-9.]+/g) ?? []).slice(0, 3).map(Number)
    expect(rgb(await computed(source.root.locator(".ui-editor-frame"), "backgroundColor"))).toEqual(rgb(await token("code-surface")))
    expect(rgb(await computed(source.input, "color"))).toEqual(rgb(await token("code-ink")))
    expect(await computed(source.input, "fontFamily")).toBe(await token("font-code"))
    const mark = source.marks("warning").first()
    expect(rgb(await computed(mark, "backgroundColor"))).toEqual(rgb(await token("editor-warning-ground")))
    expect(rgb(await computed(mark, "textDecorationColor"))).toEqual(rgb(await token("editor-warning")))
    const icon = source.root.locator('[data-editor="numbers"] [data-editor="icon"][data-severity="error"]').first()
    expect(rgb(await computed(icon, "backgroundColor"))).toEqual(rgb(await token("error")))
    mkdirSync(SHOTS, {recursive: true})
    await source.root.locator(".ui-editor-marker").first().focus()
    await page.screenshot({path: `${SHOTS}editor-${scheme}.png`, fullPage: true})
    await context.close()
  })
}

// The overlay's marks lie under the characters they mark at each font size and zoom: the code box
// with the overlay's text shown in the code's ink and the textarea's text hidden is the image of the
// code box with the textarea's text alone, but for the anti-aliasing of glyphs a fraction of a pixel
// apart; no shift by a device pixel brings the two closer (alignment). The font size is the reader's (the root
// font size, which the tokens' rem sizes follow), the zoom a device scale or the page's zoom.
for (const scheme of ["dark", "light"]) {
  for (const size of ["100%", "150%"]) {
    for (const [zoom, scale, cssZoom] of [["1x", 1, ""], ["1.5x", 1, "1.5"], ["2x", 2, ""]]) {
      test(`in the ${scheme} mode at the font size ${size} and the zoom ${zoom} the overlay covers the textarea's text`, async ({browser}) => {
        const {context, page, source} = await lookPage(browser, scheme, scale)
        await page.evaluate(([s, z]) => {
          document.documentElement.style.fontSize = s
          document.documentElement.style.zoom = z
        }, [size, cssZoom])
        await source.input.evaluate(el => el.blur())
        const code = source.root.locator(".ui-editor-code")
        const name = `editor-${scheme}-${size.replace("%", "")}-${zoom}`
        mkdirSync(SHOTS, {recursive: true})
        await source.root.screenshot({path: `${SHOTS}${name}.png`})
        const shot = async css => {
          const style = await page.addStyleTag({content: css})
          const image = await code.screenshot()
          await style.evaluate(el => el.remove())
          return image
        }
        const textarea = await shot(ALIGN.textarea)
        const overlay = await shot(ALIGN.overlay)
        writeFileSync(`${SHOTS}${name}-textarea.png`, textarea)
        writeFileSync(`${SHOTS}${name}-overlay.png`, overlay)
        const {same, shifted} = await alignment(page, textarea, overlay)
        expect(same * 2, `${name}: the overlay's text lies off the textarea's`).toBeLessThan(shifted)
        const shown = await drawn(source.root)
        expect(shown.texts).toEqual(shown.lines)
        expect(shown.onTheirNumbers).toBe(true)
        await context.close()
      })
    }
  }
}
