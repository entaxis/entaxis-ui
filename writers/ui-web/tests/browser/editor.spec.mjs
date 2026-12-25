// The code editor and the code view in a browser (records/console-design.md D129 to D136): the
// synthetic editor page of writers/fixtures/jsx/editor as the writer wrote it
// (tests/golden/editor-page), with the console's app.css and the runtime, served by routes of the
// case's own browser context, which answer GET _/editor/check with the check the case sets, in the
// shapes entaxis-studio answers (its ui/studio.spec, src/source.rs and src/document.rs, branch
// model2), and take POST _/editor/source, and POST _/editor/find of the form that sends itself
// (records/page-decisions.md D246), whose answer waits while the case holds it. The page clock is installed, so a poll happens when the
// case runs the clock. Each case reads the texts it expects from the page's live program (D83),
// never holding a message of its own. The look is written as screenshots for review, in both modes,
// at several font sizes and zoom levels, and the overlay's text is held to cover the textarea's text
// pixel for pixel. Its source and check, editor-look.json, are spec's real output at the pin d0572a4
// for a synthetic unit: the runs of `spec tokens --json` cut into studio's lines, and the
// diagnostics of `spec check --json` with studio's places.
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
const LOOK = JSON.parse(readFileSync(new URL("editor-look.json", import.meta.url), "utf8"))
const PATH = LOOK.source.path

/** A check as GET _/editor/check answers it: an empty source of PATH that passes, and no markers, with `over`. */
const check = (over = {}) => ({
  caption: "", source: {index: 0, path: PATH, text: "", lines: []}, diagnostics: [], notes: [], verdict: "passes", held: false, part: "all",
  parts: [{name: "types", title: "The types"}, {name: "views", title: "The views"}], ...over,
})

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
    if (request.method() === "POST" && pathname === "/_/editor/find") {
      const {args} = JSON.parse(request.postData())
      svc.finds.push(args)
      await svc.waits
      if (svc.drops) {
        svc.drops = false
        return route.abort()
      }
      const body = JSON.stringify({word: args.word.value, lines: args.word.value.length})
      return route.fulfill({status: 200, contentType: "application/json", body})
    }
    if (request.method() === "POST" && pathname === "/_/editor/hold") {
      svc.check = {...svc.check, held: !svc.check.held}
      return route.fulfill({status: 200, contentType: "application/json", body: "{}"})
    }
    return route.fulfill({status: 404, contentType: "text/plain", body: "404 page not found\n"})
  })
}

const test = base.extend({
  svc: async ({}, use) => use({check: check(), posted: [], afterPost: null, finds: [], waits: null, drops: false}),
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

/** A range of a place as studio answers it: from a line and column to an end line and end column, all from 1. */
const range = ([line, column], [endLine, endColumn]) => ({line, column, endLine, endColumn})

/** A diagnostic of spec's as studio answers it, in the file `file` (the source's by default). */
const diagnostic = (from, to, severity, message, file = PATH) => ({
  severity, code: "c", message, rendered: `${severity}[c]: ${message}`, span: {file, start: 0, end: 0, at: range(from, to), text: ""},
})

/** A marker of the notes, of ui::Marker. */
const noted = (from, to, severity, message) => ({severity, message, span: {file: "notes", at: range(from, to)}})

/** The parts of the editor `id` (caption, source or notes) of the form, or of the view (`view`). */
function parts(page, id) {
  const root = page.locator(`[id="editor.live.${id === "view" ? "view" : `form.${id}`}"]`)
  return {
    root,
    input: root.locator('[data-editor="input"]'),
    overlay: root.locator('[data-editor="overlay"]'),
    numbers: root.locator('[data-editor="numbers"]'),
    list: root.locator('[data-editor="list"]'),
    note: root.locator("[data-changed]"),
    marks: severity => root.locator(`[data-editor="overlay"] mark[data-severity="${severity}"]`),
    line: n => root.locator('[data-editor="overlay"] .ui-editor-line').nth(n - 1),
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
  const severity = said(messages[m.severity])
  return said(messages.marker, {severity, line: m.span.at.line, column: m.span.at.column, message: m.message})
}

const escaped = text => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")

/** The textarea's state: its text, its selection, its scroll position and whether it has the focus. */
const state = input => input.evaluate(el => ({
  value: el.value, start: el.selectionStart, end: el.selectionEnd, top: el.scrollTop, left: el.scrollLeft,
  focused: document.activeElement === el,
}))

/** The overlay's lines as their texts, and whether each lies on its number; an editor's lines of its textarea. */
const drawn = root => root.evaluate(el => {
  const input = el.querySelector('[data-editor="input"]')
  const lines = [...el.querySelector('[data-editor="overlay"]').children]
  const numbers = [...el.querySelector('[data-editor="numbers"]').children]
  return {
    texts: lines.map(l => l.textContent),
    numbers: numbers.map(n => n.textContent),
    onTheirNumbers: lines.every((l, i) => Math.abs(l.getBoundingClientRect().top - numbers[i].getBoundingClientRect().top) < 0.5),
    lines: input ? input.value.split("\n") : null,
  }
})

/** The value of the theme's token `--ui-<name>` and a computed color as their three channels. */
const token = (page, name) => page.evaluate(n => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${n}`).trim(), name)
const computed = (locator, property) => locator.evaluate((el, p) => getComputedStyle(el)[p], property)
const rgb = text => (text.match(/[0-9.]+/g) ?? []).slice(0, 4).map(Number)

const SOURCE = "type Ticket {\n    title : Txt\n    owner : Text\n}"

test("typing keeps the markers where they are while the data does not change", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  await source.input.fill(SOURCE)
  svc.check.diagnostics = [diagnostic([2, 13], [2, 16], "error", "unknown type Txt"), diagnostic([1, 6], [1, 12], "warning", "no state")]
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
  svc.check.diagnostics = [diagnostic([25, 6], [25, 8], "error", "first")]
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
  svc.check = check({
    diagnostics: [diagnostic([40, 1], [41, 5], "warning", "second"), diagnostic([10, 9], [10, 30], "note", "third")],
    notes: [noted([2, 1], [2, 8], "warning", "a finding")],
  })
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
  await expect(source.list.getByRole("button")).toHaveText(svc.check.diagnostics.map(m => markerText(messages, m)))
  // The scroll position follows the textarea's as the person scrolls.
  await source.input.evaluate(el => { el.scrollTop = 120 })
  await expect.poll(() => source.overlay.evaluate(el => el.scrollTop)).toBe(120)
  await expect.poll(() => source.numbers.evaluate(el => el.scrollTop)).toBe(120)
})

test("a marker of another file, or without a place or a range, is not drawn", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  await source.input.fill(SOURCE)
  svc.check.diagnostics = [
    diagnostic([2, 13], [2, 16], "error", "here"),
    diagnostic([1, 1], [1, 5], "error", "elsewhere", "other.spec"),
    {severity: "warning", code: "c", message: "no place", rendered: ""},
    {severity: "warning", code: "c", message: "an unread file", rendered: "", span: {file: PATH, start: 0, end: 1}},
  ]
  await page.clock.runFor(2000)
  const messages = await editorMessages(page, true)
  await expect(source.list.getByRole("button")).toHaveText([markerText(messages, svc.check.diagnostics[0])])
  await expect(source.marks("error")).toHaveText(["Txt"])
  await expect(source.marks("warning")).toHaveCount(0)
})

test("the list of the markers is reached by keyboard, each moving the caret to its range, and describes the textarea", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  const notes = parts(page, "notes")
  const text = Array.from({length: 40}, (_, i) => `entry ${i + 1} : Text`).join("\n")
  await source.input.fill(text)
  const markers = [
    diagnostic([3, 1], [3, 6], "error", "unknown entry"),
    diagnostic([18, 7], [18, 9], "warning", "unused entry"),
    diagnostic([35, 12], [35, 99], "note", "a note past the line's end"),
  ]
  svc.check.diagnostics = markers
  await page.clock.runFor(2000)
  const messages = await editorMessages(page, true)
  const buttons = markers.map(m => source.list.getByRole("button", {name: markerText(messages, m), exact: true}))
  await expect(buttons[2]).toBeVisible()
  await expect(source.root.getByRole("group", {name: said(messages.heading), exact: true})).toBeVisible()
  for (const m of markers) await expect(source.input).toHaveAccessibleDescription(new RegExp(escaped(markerText(messages, m))))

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
  await expect(source.line(1)).toHaveText("en  try 1 : Text")
  // In the notes, where the author does not, Tab moves the focus on: the notes have no markers, so
  // to the remark, the verdict, and from there to the form's button.
  await notes.input.focus()
  await page.keyboard.press("Tab")
  await expect(page.getByRole("textbox", {name: "Remark"})).toBeFocused()
  await page.keyboard.press("Tab")
  await expect(page.getByRole("radio", {name: "Passes"})).toBeFocused()
  await page.keyboard.press("Tab")
  await expect(page.getByRole("button", {name: "Save and check"})).toBeFocused()
  expect(await notes.input.inputValue()).toBe("")
})

test("the form posts each field's draft as its text, and the check that follows redraws the markers over the kept draft", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  const notes = parts(page, "notes")
  const sourceText = "type Größe {\n\tname : Text\n}\n😀 変数\n"
  const notesText = "名前 holds 👍🏽 and a tab:\there"
  await source.input.fill(sourceText)
  await notes.input.fill(notesText)
  // A text field of several lines (D240) takes a line break where one of one line sends the form.
  const remark = page.getByRole("textbox", {name: "Remark"})
  await remark.focus()
  await page.keyboard.type("Look at")
  await page.keyboard.press("Enter")
  await page.keyboard.type("the emoji")
  expect(svc.posted).toEqual([])
  svc.afterPost = check({
    diagnostics: [diagnostic([4, 3], [4, 5], "error", "unknown name 変数")],
    notes: [noted([1, 10], [1, 11], "error", "an emoji")],
  })
  await page.getByRole("button", {name: "Save and check"}).click()
  await expect.poll(() => svc.posted.length).toBe(1)
  expect(svc.posted[0]).toBe(JSON.stringify({
    args: {caption: {kind: "text", value: ""}, source: {kind: "text", value: sourceText}, notes: {kind: "text", value: notesText}, remark: {kind: "text", value: "Look at\nthe emoji"}, verdict: {kind: "member", name: "passes"}},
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

test("a button copies a text of the data, and says it where the browser does not let it", async ({editor: page}) => {
  const copy = page.locator('[id="editor.live.path"]')
  const button = copy.getByRole("button", {name: "Copy the path of the source"})
  const {messages} = (await program(page)).bindings.find(b => b.copy)
  // The clipboard of the page's own, which keeps what it is given or refuses it.
  await page.evaluate(() => {
    globalThis.taken = []
    globalThis.refuses = false
    Object.defineProperty(navigator, "clipboard", {configurable: true, value: {
      async writeText(text) {
        if (globalThis.refuses) throw new DOMException("not allowed", "NotAllowedError")
        globalThis.taken.push(text)
      },
    }})
  })
  await expect(copy.getByRole("status")).toHaveText("")
  await button.click()
  await expect(copy.getByRole("status")).toHaveText(said(messages.copied))
  expect(await page.evaluate(() => globalThis.taken)).toEqual([PATH])
  await page.evaluate(() => { globalThis.refuses = true })
  await button.click()
  await expect(copy.getByRole("status")).toHaveText(said(messages.refused, {text: PATH}))
  expect(await page.evaluate(() => globalThis.taken)).toEqual([PATH])
})

test("a check that breaks a marker's shape fails the read by name and keeps the markers shown", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  await source.input.fill("one\ntwo")
  svc.check.diagnostics = [diagnostic([2, 1], [2, 4], "error", "bad")]
  await page.clock.runFor(2000)
  await expect(source.marks("error")).toHaveText(["two"])
  svc.check.diagnostics = [diagnostic([2, 4], [2, 1], "error", "backwards")]
  await page.clock.runFor(2000)
  const query = (await program(page)).bindings.find(b => b.query && b.messages).messages
  const failed = said(query.answer, {detail: "marker 1: its range ends before it starts"})
  await expect(page.getByRole("status").filter({hasText: failed})).toHaveCount(1)
  await expect(source.marks("error")).toHaveText(["two"])
  expect(await source.input.inputValue()).toBe("one\ntwo")
})

test("the source takes its first text from the data, in its classes' colors, and a line the person changes shows plain", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  svc.check = check({source: LOOK.source, diagnostics: LOOK.diagnostics})
  await page.clock.runFor(2000)
  await expect(source.input).toHaveValue(LOOK.source.text)
  const shown = await drawn(source.root)
  expect(shown.texts).toEqual(shown.lines)
  expect(shown.onTheirNumbers).toBe(true)
  // The overlay draws the text, each run in its class's color; the textarea's own is transparent
  // above it, its caret the code's ink.
  expect(rgb(await computed(source.input, "color"))[3]).toBe(0)
  expect(rgb(await computed(source.input, "caretColor"))).toEqual(rgb(await token(page, "code-ink")))
  const keyword = source.line(4).locator('[data-class="keyword"]')
  await expect(keyword).toHaveText("type")
  expect(rgb(await computed(keyword, "color"))).toEqual(rgb(await token(page, "syntax-keyword")))
  expect(rgb(await computed(source.line(3).locator('[data-class="comment"]'), "color"))).toEqual(rgb(await token(page, "syntax-comment")))
  // spec's diagnostic marks its range in its run's class.
  const mark = source.marks("error")
  await expect(mark).toHaveText(["Txt"])
  await expect(mark).toHaveAttribute("data-class", "type")
  expect(rgb(await computed(mark, "color"))).toEqual(rgb(await token(page, "syntax-type")))
  // A line the person changes shows plain until the data has it; the others keep their classes.
  await source.input.evaluate(el => {
    el.focus()
    const at = el.value.indexOf("Closed") + "Closed".length
    el.setSelectionRange(at, at)
  })
  await page.keyboard.type(" | Lost")
  await expect(source.line(4)).toHaveText("type Status = Open | Closed | Lost")
  await expect(source.line(4).locator("[data-class]")).toHaveCount(0)
  expect(rgb(await computed(source.line(4), "color"))).toEqual(rgb(await token(page, "code-ink")))
  await expect(source.line(6).locator('[data-class="type"]')).toHaveText("Ticket")
  const lines = LOOK.source.text.replace("Closed", "Closed | Lost")
  await page.clock.runFor(2000)
  await expect(source.input).toHaveValue(lines)
  // The data comes to hold the draft: its classes show again.
  const runs = structuredClone(LOOK.source.lines)
  runs[3].runs.push({text: " ", class: null}, {text: "|", class: "operator"}, {text: " ", class: null}, {text: "Lost", class: "state"})
  svc.check = check({source: {...LOOK.source, text: lines, lines: runs}, diagnostics: LOOK.diagnostics})
  await page.clock.runFor(2000)
  await expect(source.line(4).locator('[data-class="state"]')).toHaveText(["Open", "Closed", "Lost"])
  await expect(source.input).toHaveValue(lines)
})

test("once edited, a poll never overwrites a draft, and the note says the data changed under it", async ({editor: page, svc}) => {
  const source = parts(page, "source")
  const caption = parts(page, "caption")
  const captionInput = page.getByRole("textbox", {name: "Caption"})
  svc.check = check({caption: "First", source: LOOK.source})
  await page.clock.runFor(2000)
  await expect(captionInput).toHaveValue("First")
  await expect(source.input).toHaveValue(LOOK.source.text)
  // Untouched, the caption follows the data.
  svc.check = check({caption: "Second", source: LOOK.source})
  await page.clock.runFor(2000)
  await expect(captionInput).toHaveValue("Second")
  // The person edits both; the data changes under them.
  await source.input.evaluate(el => {
    el.focus()
    el.setSelectionRange(8, 8)
    el.scrollTop = 0
  })
  await page.keyboard.type(" draft")
  await captionInput.fill("Mine")
  const typed = await state(source.input)
  expect(typed.value.split("\n")[0]).toBe("spec 0.1 draft")
  await expect(source.note).toHaveText("")
  const moved = {...LOOK.source, text: `${LOOK.source.text}# more\n`, lines: [...LOOK.source.lines, {line: 14, runs: [{text: "# more", class: "comment"}]}]}
  svc.check = check({caption: "Third", source: moved})
  await page.clock.runFor(2000)
  await expect(captionInput).toHaveValue("Mine")
  expect(await state(source.input)).toEqual(typed)
  const changed = (await program(page)).bindings.find(b => b.initial).messages.changed
  await expect(source.note).toHaveText(said(changed, {label: "Source"}))
  await expect(caption.note).toHaveText(said(changed, {label: "Caption"}))
  await expect(page.getByRole("status").filter({hasText: said(changed, {label: "Source"})})).toHaveCount(1)
  // Further polls keep the drafts and the notes.
  await page.clock.runFor(4000)
  expect(await state(source.input)).toEqual(typed)
  await expect(captionInput).toHaveValue("Mine")
  // The data back where the draft began: nothing changed under it.
  svc.check = check({caption: "Second", source: LOOK.source})
  await page.clock.runFor(2000)
  await expect(source.note).toHaveText("")
  await expect(caption.note).toHaveText("")
  expect(await state(source.input)).toEqual(typed)
  // The data takes the draft: the draft follows the data again. The next check is set once the
  // page has this one.
  svc.check = check({caption: "Mine", source: {...LOOK.source, text: typed.value}})
  await Promise.all([page.waitForResponse(r => r.url().endsWith("/_/editor/check")), page.clock.runFor(2000)])
  svc.check = check({caption: "Fourth", source: LOOK.source})
  await page.clock.runFor(2000)
  await expect(captionInput).toHaveValue("Fourth")
  await expect(source.input).toHaveValue(LOOK.source.text)
  await expect(source.note).toHaveText("")
})

test("a choice takes its first option from the data until the person chooses, and says that the data changed after", async ({editor: page, svc}) => {
  const verdict = page.getByRole("group", {name: "Verdict"})
  const passes = verdict.getByRole("radio", {name: "Passes"})
  const back = verdict.getByRole("radio", {name: "Goes back"})
  const note = verdict.getByRole("status")
  const poll = async over => {
    svc.check = check(over)
    await Promise.all([page.waitForResponse(r => r.url().endsWith("/_/editor/check")), page.clock.runFor(2000)])
  }
  await expect(passes).toBeChecked()
  // Untouched, the choice follows the data. A value that is no option's chooses none, and the next one does again.
  await poll({verdict: "back"})
  await expect(back).toBeChecked()
  await poll({verdict: "later"})
  await expect(back).not.toBeChecked()
  await expect(passes).not.toBeChecked()
  await poll({verdict: "back"})
  await expect(back).toBeChecked()
  // The person chooses: a poll keeps it, and the note tells of a change after it alone.
  await passes.check()
  await poll({verdict: "back", caption: "Same verdict"})
  await expect(page.getByRole("textbox", {name: "Caption"})).toHaveValue("Same verdict")
  await expect(passes).toBeChecked()
  await expect(note).toHaveText("")
  await poll({verdict: "later"})
  const {messages} = (await program(page)).bindings.find(b => b.initial && b.label === "Verdict")
  await expect(note).toHaveText(said(messages.changed, {label: "Verdict"}))
  await expect(passes).toBeChecked()
  // The data comes to hold the choice, which follows it again.
  await poll({verdict: "passes"})
  await expect(note).toHaveText("")
  await poll({verdict: "back"})
  await expect(back).toBeChecked()
  await page.getByRole("button", {name: "Save and check"}).click()
  await expect.poll(() => svc.posted.length).toBe(1)
  expect(JSON.parse(svc.posted[0]).args.verdict).toEqual({kind: "member", name: "back"})
})

/** The form that finds a word, what it was sent and the words of it, in order. */
function finder(page, svc) {
  const form = page.getByRole("form", {name: "Find"})
  return {
    form,
    word: form.getByRole("textbox", {name: "Word"}),
    part: form.getByRole("combobox", {name: "Look in"}),
    words: () => svc.finds.map(args => args.word.value),
  }
}

test("a form that binds Change sends itself, one request at a time, and always the last change", async ({editor: page, svc}) => {
  const {form, word, words} = finder(page, svc)
  let answer
  svc.waits = new Promise(done => { answer = done })
  await word.pressSequentially("type")
  // The first letter is under way; the others wait for its answer and go together.
  await expect.poll(words).toEqual(["t"])
  await expect(form).toHaveAttribute("aria-busy", "true")
  svc.waits = null
  answer()
  await expect(form.getByText("4 lines hold type")).toBeVisible()
  expect(words()).toEqual(["t", "type"])
  await expect(word).toBeFocused()
  await expect(word).toHaveValue("type")
  // A reading of the data sends nothing, Enter sends at once and leaves the page where it is.
  svc.check = check({caption: "Read again", part: "types"})
  await page.clock.runFor(2000)
  await expect(page.getByRole("textbox", {name: "Caption"})).toHaveValue("Read again")
  expect(words()).toEqual(["t", "type"])
  await word.press("Enter")
  await expect.poll(words).toEqual(["t", "type", "type"])
  expect(page.url()).toBe(`${ORIGIN}editor.html`)
})

test("a form that binds Change sends no entry that does not hold, marks it, and sends an optional one as it comes and goes", async ({editor: page, svc}) => {
  const {form, word, words} = finder(page, svc)
  const most = form.getByRole("checkbox", {name: "Only the first lines"})
  const count = form.getByRole("textbox", {name: "How many"})
  await most.check()
  await count.fill("x")
  await expect(count).not.toHaveAttribute("aria-invalid", "true")
  await count.press("Tab")
  await expect(count).toHaveAttribute("aria-invalid", "true")
  await word.fill("a")
  expect(words()).toEqual([])
  await count.fill("3")
  await expect(count).not.toHaveAttribute("aria-invalid", "true")
  await expect.poll(() => svc.finds.map(args => args.most)).toEqual([{kind: "nat", value: 3}])
  await expect(form.getByText("1 lines hold a")).toBeVisible()
  await most.uncheck()
  await expect.poll(() => svc.finds.map(args => args.most)).toEqual([{kind: "nat", value: 3}, undefined])
})

test("a change waits for the reads after a request of unknown outcome, and is sent then", async ({editor: page, svc}) => {
  const {form, word, words} = finder(page, svc)
  let answer
  svc.waits = new Promise(done => { answer = done })
  svc.drops = true
  await word.pressSequentially("ab")
  await expect.poll(words).toEqual(["a"])
  const read = page.waitForResponse(r => r.url().endsWith("/_/editor/check"))
  svc.waits = null
  answer()
  await read
  await expect(form.getByText("2 lines hold ab")).toBeVisible()
  expect(words()).toEqual(["a", "ab"])
})

test("a choice of one line is a list that opens, whose entries come from the data", async ({editor: page, svc}) => {
  const {form, part} = finder(page, svc)
  const chosen = () => part.evaluate(el => el.selectedOptions[0].textContent)
  const poll = async over => {
    svc.check = check(over)
    await Promise.all([page.waitForResponse(r => r.url().endsWith("/_/editor/check")), page.clock.runFor(2000)])
  }
  await expect(part.getByRole("option")).toHaveText(["The whole source", "The types", "The views"])
  await expect.poll(chosen).toBe("The whole source")
  // Untouched, it follows the data. A value that no entry has chooses none, which the browser refuses to send.
  await poll({part: "views"})
  await expect(part).toHaveValue("views")
  await poll({part: "gone"})
  await expect(part).toHaveValue("")
  expect(await part.evaluate(el => el.validity.valueMissing)).toBe(true)
  await poll({part: "views"})
  await expect(part).toHaveValue("views")
  expect(svc.finds).toEqual([])
  // The person chooses, and the form sends the member. A poll keeps it, also as the entries change around it.
  await part.selectOption("types")
  await expect.poll(() => svc.finds.map(args => args.part)).toEqual([{kind: "member", name: "types"}])
  await poll({part: "views", parts: [{name: "tests", title: "The tests"}, {name: "types", title: "The types"}]})
  await expect(part.getByRole("option")).toHaveText(["The whole source", "The tests", "The types"])
  await expect(part).toHaveValue("types")
  // Its entry is gone: there is no answer of the person's left, and it follows the data again.
  await poll({part: "tests", parts: [{name: "tests", title: "The tests"}]})
  await expect(part).toHaveValue("tests")
  await expect(form.getByRole("status")).toHaveText([""])
})

test("a button that stays pressed says whether what it chose holds, and shows it", async ({editor: page, svc}) => {
  const hold = page.getByRole("button", {name: "Hold"})
  const ground = name => page.evaluate(n => {
    const probe = document.body.appendChild(document.createElement("i"))
    probe.style.background = `var(--ui-${n})`
    const color = getComputedStyle(probe).backgroundColor
    probe.remove()
    return color
  }, name)
  await expect(hold).toHaveAttribute("aria-pressed", "false")
  await expect(hold).toHaveCSS("background-color", await ground("control"))
  await hold.click()
  await page.mouse.move(0, 0)
  await expect(hold).toHaveAttribute("aria-pressed", "true")
  await expect(hold).toHaveCSS("background-color", await ground("accent"))
  svc.check = check()
  await page.clock.runFor(2000)
  await expect(hold).toHaveAttribute("aria-pressed", "false")
})

test("the code view shows its lines in their classes' colors, numbered, with the markers of its file", async ({editor: page, svc}) => {
  const view = parts(page, "view")
  const lines = structuredClone(LOOK.source.lines)
  // A class spec may add later: plain code, no refusal.
  lines[0].runs[2].class = "attribute"
  const markers = [
    ...LOOK.diagnostics,
    diagnostic([6, 6], [7, 7], "warning", "a range over two lines"),
    diagnostic([1, 1], [1, 5], "error", "elsewhere", "other.spec"),
  ]
  svc.check = check({source: {...LOOK.source, lines}, diagnostics: markers})
  await page.clock.runFor(2000)
  // The answer comes in the time of the network, which the page's clock does not hold.
  await expect(view.overlay.locator(":scope > *")).toHaveCount(LOOK.source.lines.length)
  const shown = await drawn(view.root)
  expect(shown.texts).toEqual(LOOK.source.text.replace(/\n$/, "").split("\n"))
  expect(shown.numbers).toEqual(LOOK.source.lines.map(l => String(l.line)))
  expect(shown.onTheirNumbers).toBe(true)
  const ink = rgb(await token(page, "code-ink"))
  for (const cls of ["keyword", "type", "field", "state", "text", "number", "comment", "operator", "punctuation", "name"]) {
    const run = view.overlay.locator(`[data-class="${cls}"]`).first()
    expect(rgb(await computed(run, "color")), cls).toEqual(rgb(await token(page, `syntax-${cls}`)))
  }
  const unknown = view.line(1).locator('[data-class="attribute"]')
  await expect(unknown).toHaveText("0.1")
  expect(rgb(await computed(unknown, "color"))).toEqual(ink)
  await expect(view.marks("error")).toHaveText(["Txt"])
  // A mark is cut where a run's class changes.
  await expect(view.marks("warning")).toHaveText(["Ticket", " ", "{", "", "\t", "title"])
  const messages = (await program(page)).bindings.find(b => b.editor?.view).messages
  const items = markers.slice(0, 2).map(m => markerText(messages, m))
  await expect(view.list.getByRole("button")).toHaveText(items)
  await expect(view.overlay).toHaveAccessibleDescription(new RegExp(escaped(items[1])))
  await expect(view.root.getByRole("group", {name: "Checked source", exact: true})).toBeVisible()
  // Its markers are reached by keyboard; each takes the focus to the lines, its mark in view.
  await view.list.getByRole("button").first().focus()
  await page.keyboard.press("Enter")
  await expect(view.overlay).toBeFocused()
  await expect(view.marks("error")).toBeInViewport()
  // New lines and markers redraw the view in place.
  svc.check = check({source: LOOK.source, diagnostics: []})
  await page.clock.runFor(2000)
  await expect(view.list.getByRole("button")).toHaveCount(0)
  await expect(view.line(1).locator('[data-class="number"]')).toHaveText("0.1")
})

for (const scheme of ["dark", "light"]) {
  test(`the code view and the highlighting editor in the ${scheme} mode are written as a screenshot`, async ({browser}) => {
    const svc = {
      check: check({
        caption: "The ticket",
        source: LOOK.source,
        diagnostics: [...LOOK.diagnostics, diagnostic([3, 51], [3, 53], "warning", "a name outside ASCII"), diagnostic([10, 13], [10, 40], "note", "a field past its line's end")],
      }),
      posted: [],
      afterPost: null,
    }
    const context = await browser.newContext({colorScheme: scheme, viewport: {width: 900, height: 1000}})
    await serve(context, svc)
    const page = await context.newPage()
    await page.goto(`${ORIGIN}editor.html`)
    const view = parts(page, "view")
    const source = parts(page, "source")
    await expect(view.marks("note")).toHaveText(["Natural", " ", "=", " ", "42", ""])
    await expect(source.marks("error")).toHaveText(["Txt"])
    mkdirSync(SHOTS, {recursive: true})
    await view.root.screenshot({path: `${SHOTS}code-view-${scheme}.png`})
    await source.root.screenshot({path: `${SHOTS}editor-highlight-${scheme}.png`})
    await page.screenshot({path: `${SHOTS}editor-page-${scheme}.png`, fullPage: true})
    await context.close()
  })
}

// The look: the editor of LOOK's source, its text from the data in its classes' colors, with spec's
// diagnostic and markers of each severity, over one line, over lines, past a line's end and below
// the text.
const LOOK_CHECK = check({
  source: LOOK.source,
  diagnostics: [
    ...LOOK.diagnostics,
    diagnostic([3, 51], [3, 53], "warning", "a name outside ASCII"),
    diagnostic([8, 21], [8, 26], "error", "no such owner"),
    diagnostic([10, 13], [10, 40], "note", "a field past its line's end"),
    diagnostic([6, 6], [7, 7], "warning", "a range over two lines"),
    diagnostic([16, 1], [16, 2], "error", "below the last line"),
  ],
  notes: [noted([1, 1], [1, 5], "warning", "a draft")],
})

/** A page of the look in `scheme`, at the device scale `scale`, the source taken from the data and checked. */
async function lookPage(browser, scheme, scale) {
  const svc = {check: LOOK_CHECK, posted: [], afterPost: null}
  const context = await browser.newContext({colorScheme: scheme, deviceScaleFactor: scale, viewport: {width: 900, height: 1000}})
  await serve(context, svc)
  const page = await context.newPage()
  await page.goto(`${ORIGIN}editor.html`)
  const source = parts(page, "source")
  const notes = parts(page, "notes")
  await expect(source.input).toHaveValue(LOOK.source.text)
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

/** Shows the textarea's text alone in the code's ink, or the overlay's text alone in the code's ink, marks and classes put aside. */
const ALIGN = {
  textarea: ".ui-editor-overlay { visibility: hidden !important } .ui-editor-input { color: var(--ui-code-ink) !important; caret-color: transparent !important }",
  overlay: ".ui-editor-overlay { color: var(--ui-code-ink) !important } .ui-editor-mark, .ui-editor-run { background: none !important; text-decoration: none !important; color: inherit !important } .ui-editor-input { color: transparent !important; caret-color: transparent !important }",
}

for (const scheme of ["dark", "light"]) {
  test(`the editor in the ${scheme} mode takes its look from the tokens and is written as a screenshot`, async ({browser}) => {
    const {context, page, source} = await lookPage(browser, scheme, 1)
    expect(rgb(await computed(source.root.locator(".ui-editor-frame"), "backgroundColor"))).toEqual(rgb(await token(page, "code-surface")))
    expect(rgb(await computed(source.overlay, "color"))).toEqual(rgb(await token(page, "code-ink")))
    expect(await computed(source.input, "fontFamily")).toBe(await token(page, "font-code"))
    const mark = source.marks("warning").first()
    expect(rgb(await computed(mark, "backgroundColor"))).toEqual(rgb(await token(page, "editor-warning-ground")))
    expect(rgb(await computed(mark, "textDecorationColor"))).toEqual(rgb(await token(page, "editor-warning")))
    const icon = source.root.locator('[data-editor="numbers"] [data-editor="icon"][data-severity="error"]').first()
    expect(rgb(await computed(icon, "backgroundColor"))).toEqual(rgb(await token(page, "error")))
    mkdirSync(SHOTS, {recursive: true})
    await source.root.locator(".ui-editor-marker").first().focus()
    await page.screenshot({path: `${SHOTS}editor-${scheme}.png`, fullPage: true})
    await context.close()
  })
}

// The overlay's text lies on the textarea's at each font size and zoom: the code box with the
// overlay's text shown in the code's ink and the textarea's text hidden is the image of the code box
// with the textarea's text alone, but for the anti-aliasing of glyphs a fraction of a pixel apart;
// no shift by a device pixel brings the two closer (alignment). The font size is the reader's (the
// root font size, which the tokens' rem sizes follow), the zoom a device scale or the page's zoom.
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
