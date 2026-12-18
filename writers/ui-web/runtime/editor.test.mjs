// The pure functions of the ui-web runtime's code editor and code view (records/console-design.md
// D105 to D112): the markers a binding gives, studio's diagnostics with their places (D110), the
// lines of classed runs (D111), the overlay's segments and the gutter's severities of a marker's
// range, the place of a line and column as a textarea's offset, the text of a marker in the list,
// the indentation Tab inserts, and the steps of a draft that takes its first text from the data
// (D112). Lines and columns count from 1, columns in Unicode code points, as spec counts the place of
// a diagnostic (spec_repl::show::line_col at the pin d0572a4, D106) and studio its places: a
// character outside the Basic Multilingual Plane is one column and two UTF-16 code units. The
// messages are the kit's defaults as the writer renders them into the synthetic editor page
// (tests/golden/editor-page).
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {test} from "node:test"
import {
  ValueError, codeLines, codeText, decodeAnswer, draftChanged, draftStep, editorLines, editorMarkers,
  indentation, markerSelection, markerText, parseJson, textOffset,
} from "./app.js"

const at = (line, column) => ({line, column})
const marker = (from, to, severity = "error", message = "m") => ({from: at(...from), to: at(...to), severity, message})
const plain = text => ({text, severity: null})
const error = text => ({text, severity: "error"})
const warning = text => ({text, severity: "warning"})
const note = text => ({text, severity: "note"})
const end = severity => ({text: "", severity, end: true})
const segments = (text, markers) => editorLines(text, markers).map(l => l.segments)

// A diagnostic as studio answers it (its ui/studio.spec Diagnostic and Place), decoded.
const diagnostic = (file, range, severity = "error", message = "m") => ({
  severity, code: "c", message, rendered: "", span: {file, start: 0n, end: 1n, text: "", ...(range && {at: range})},
})
const range = (line, column, endLine, endColumn) => ({line, column, endLine, endColumn})

test("markers decode from studio's diagnostics, their places' ranges from 1; an absent list holds none", () => {
  const given = [
    diagnostic("door.spec", range(1n, 2n, 3n, 1n), "error", "unknown name"),
    diagnostic("door.spec", range(2n, 1n, 2n, 9007199254740993n), "note", ""),
    {severity: "warning", message: "unused", span: {file: "door.spec", at: range(4, 4, 4, 4)}},
  ]
  assert.deepEqual(editorMarkers(given), [
    {from: at(1, 2), to: at(3, 1), severity: "error", message: "unknown name"},
    {from: at(2, 1), to: at(2, Number.MAX_SAFE_INTEGER), severity: "note", message: ""},
    {from: at(4, 4), to: at(4, 4), severity: "warning", message: "unused"},
  ])
  assert.deepEqual(editorMarkers(undefined), [])
  assert.deepEqual(editorMarkers([]), [])
})

test("a marker without a place, without a range or in another file than the editor's is not drawn", () => {
  const given = [
    {severity: "error", message: "no place"},
    diagnostic("door.spec", undefined, "error", "unread file"),
    diagnostic("other.spec", range(1, 1, 1, 2), "error", "elsewhere"),
    diagnostic("door.spec", range(1, 1, 1, 2), "warning", "here"),
  ]
  assert.deepEqual(editorMarkers(given, "door.spec").map(m => m.message), ["here"])
  assert.deepEqual(editorMarkers(given).map(m => m.message), ["elsewhere", "here"])
})

test("a marker of another shape, another severity, a place before line or column 1 or a range that ends before it starts fails by name", () => {
  const m = (over = {}, at = {}) => [{severity: "error", message: "x", span: {file: "f", at: {...range(1, 1, 1, 2), ...at}}, ...over}]
  assert.throws(() => editorMarkers("x"), /the markers "x" are no list/)
  assert.throws(() => editorMarkers([1]), /marker 1: 1 is no marker/)
  assert.throws(() => editorMarkers(m({}, {line: 0})), /marker 1 line: 0 is no natural from 1/)
  assert.throws(() => editorMarkers(m({}, {endColumn: 0})), /marker 1 endColumn: 0 is no natural from 1/)
  assert.throws(() => editorMarkers(m({}, {endLine: undefined})), /marker 1 endLine: undefined is no natural from 1/)
  assert.throws(() => editorMarkers(m({}, {line: 2})), /marker 1: its range ends before it starts/)
  assert.throws(() => editorMarkers(m({}, {column: 3})), /marker 1: its range ends before it starts/)
  assert.throws(() => editorMarkers(m({severity: "info"})), /marker 1: the severity "info" is none of error, warning, note/)
  assert.throws(() => editorMarkers(m({severity: "Error"})), /is none of error, warning, note/)
  assert.throws(() => editorMarkers(m({message: undefined})), /marker 1: undefined is no message/)
  assert.throws(() => editorMarkers(m({span: "f:1:1"})), /marker 1: "f:1:1" is no place/)
  assert.throws(() => editorMarkers(m({span: {at: range(1, 1, 1, 1)}})), /marker 1: undefined names no file/)
  assert.throws(() => editorMarkers(m({span: {file: "f", at: [1, 1]}})), /marker 1: \[1,1\] is no range/)
  assert.throws(() => editorMarkers([...m(), ...m({message: 7})]), ValueError)
})

test("a range on one line marks its characters from `from` up to `to`, excluded", () => {
  assert.deepEqual(segments("let x = 1", [marker([1, 5], [1, 6])]), [[plain("let "), error("x"), plain(" = 1")]])
  assert.deepEqual(segments("let x = 1", [marker([1, 1], [1, 10])]), [[error("let x = 1")]])
  assert.deepEqual(segments("let x = 1", []), [[plain("let x = 1")]])
  assert.deepEqual(segments("", []), [[]])
})

test("a range over several lines marks the rest of its first line, the lines between and the start of its last, and each line end it goes past", () => {
  assert.deepEqual(segments("abc\ndefgh\nij", [marker([1, 2], [3, 2], "warning")]), [
    [plain("a"), warning("bc"), end("warning")],
    [warning("defgh"), end("warning")],
    [warning("i"), plain("j")],
  ])
  // A range that ends at the start of a line marks the line break before it, nothing of the line.
  assert.deepEqual(segments("ab\ncd", [marker([1, 1], [2, 1])]), [[error("ab"), end("error")], [plain("cd")]])
  // An empty line inside a range shows only the end it goes past.
  assert.deepEqual(segments("a\n\nb", [marker([1, 1], [3, 2])]), [[error("a"), end("error")], [end("error")], [error("b")]])
})

test("a range past the end of a line marks its characters and the line's end; one past the text the end of its last line", () => {
  assert.deepEqual(segments("abc", [marker([1, 2], [1, 9])]), [[plain("a"), error("bc"), end("error")]])
  assert.deepEqual(segments("abc", [marker([1, 5], [1, 7])]), [[plain("abc"), end("error")]])
  assert.deepEqual(segments("abc", [marker([1, 4], [1, 5])]), [[plain("abc"), end("error")]])
  assert.deepEqual(segments("abc\nde", [marker([5, 1], [5, 3], "note")]), [[plain("abc")], [plain("de"), end("note")]])
  assert.deepEqual(segments("abc\nde", [marker([2, 2], [9, 1])]), [[plain("abc")], [plain("d"), error("e"), end("error")]])
  // The end of the text after its last line feed is an empty last line.
  assert.deepEqual(segments("abc\n", [marker([2, 1], [2, 2])]), [[plain("abc")], [end("error")]])
})

test("an empty range marks the character at its place, or the end of its line past the last one", () => {
  assert.deepEqual(segments("abc", [marker([1, 2], [1, 2])]), [[plain("a"), error("b"), plain("c")]])
  assert.deepEqual(segments("abc", [marker([1, 4], [1, 4])]), [[plain("abc"), end("error")]])
})

test("where markers overlap, the gravest shows: an error over a warning over a note", () => {
  const text = "abcdef"
  const ms = [marker([1, 1], [1, 7], "note"), marker([1, 2], [1, 6], "warning"), marker([1, 3], [1, 4], "error")]
  assert.deepEqual(segments(text, ms), [[note("a"), warning("b"), error("c"), warning("de"), note("f")]])
  assert.deepEqual(segments(text, [marker([1, 3], [1, 4], "error"), marker([1, 1], [1, 9], "note")]), [
    [note("ab"), error("c"), note("def"), end("note")],
  ])
})

test("each line's gutter shows the gravest marker on it, its end included, or none", () => {
  const lines = editorLines("one\ntwo\nthree\nfour", [
    marker([1, 4], [1, 4], "note"),
    marker([2, 1], [2, 2], "warning"),
    marker([2, 3], [2, 4], "error"),
    marker([4, 1], [4, 2], "note"),
  ])
  assert.deepEqual(lines.map(l => l.severity), ["note", "error", null, "note"])
})

test("columns count code points: a CJK character and an emoji are one column each", () => {
  assert.deepEqual(segments("変数名 = 値", [marker([1, 1], [1, 4])]), [[error("変数名"), plain(" = 値")]])
  assert.deepEqual(segments("変数名 = 値", [marker([1, 7], [1, 8])]), [[plain("変数名 = "), error("値")]])
  assert.deepEqual(segments("😀x😀y", [marker([1, 2], [1, 3])]), [[plain("😀"), error("x"), plain("😀y")]])
  assert.deepEqual(segments("😀x😀y", [marker([1, 3], [1, 4])]), [[plain("😀x"), error("😀"), plain("y")]])
  // A thumb with a skin tone is two code points, a family joined by zero-width joiners five.
  assert.deepEqual(segments("👍🏽z", [marker([1, 3], [1, 4])]), [[plain("👍🏽"), error("z")]])
  assert.deepEqual(segments("👨‍👩‍👧!", [marker([1, 6], [1, 7])]), [[plain("👨‍👩‍👧"), error("!")]])
  // Past the end of a line of emoji, by its code points, not its UTF-16 code units.
  assert.deepEqual(segments("😀😀", [marker([1, 3], [1, 4])]), [[plain("😀😀"), end("error")]])
  assert.deepEqual(segments("😀😀\n値", [marker([1, 2], [2, 2], "warning")]), [
    [plain("😀"), warning("😀"), end("warning")],
    [warning("値")],
  ])
})

test("a mark covers whole characters as a person sees them, never a part of a grapheme cluster", () => {
  // The thumb's skin tone, the family's members and joiners, an accent after its letter: a marker
  // over one code point of a cluster marks the cluster, the gravest marker over any of its parts.
  assert.deepEqual(segments("👍🏽z", [marker([1, 1], [1, 2])]), [[error("👍🏽"), plain("z")]])
  assert.deepEqual(segments("👍🏽z", [marker([1, 2], [1, 3], "note")]), [[note("👍🏽"), plain("z")]])
  assert.deepEqual(segments("a👨‍👩‍👧!", [marker([1, 4], [1, 5], "warning")]), [[plain("a"), warning("👨‍👩‍👧"), plain("!")]])
  assert.deepEqual(segments("e\u0301x", [marker([1, 2], [1, 3])]), [[error("e\u0301"), plain("x")]])
  assert.deepEqual(segments("e\u0301x", [marker([1, 1], [1, 2], "note"), marker([1, 2], [1, 3], "error")]), [[error("e\u0301"), plain("x")]])
  // The columns stay code points: the x after the accented e is column 3.
  assert.deepEqual(segments("e\u0301x", [marker([1, 3], [1, 4])]), [[plain("e\u0301"), error("x")]])
})

test("the overlay's segments of each line hold the line's text, so its marks lie under the characters they mark", () => {
  const text = "type 😀 {\n    名前 : Text\n}\n"
  const ms = [marker([1, 6], [2, 7]), marker([2, 5], [2, 7], "warning"), marker([3, 1], [9, 9], "note")]
  editorLines(text, ms).forEach((line, i) => {
    assert.equal(line.segments.map(s => s.text).join(""), text.split("\n")[i])
  })
})

test("a place is its offset in UTF-16 code units, counted as spec counts a diagnostic's line and column", () => {
  // spec_repl::show::line_col: "äb\ncd" at byte 2 is 1:2, and spec's render test places byte 9 of
  // `a\n"äö" x\n` at 2:6, the x.
  assert.equal("äb\ncd"[textOffset("äb\ncd", at(1, 2))], "b")
  assert.equal('a\n"äö" x\n'[textOffset('a\n"äö" x\n', at(2, 6))], "x")
  const text = "😀x\n変数\n"
  assert.equal(textOffset(text, at(1, 1)), 0)
  assert.equal(textOffset(text, at(1, 2)), 2)
  assert.equal(textOffset(text, at(1, 3)), 3)
  assert.equal(textOffset(text, at(1, 99)), 3)
  assert.equal(textOffset(text, at(2, 2)), 5)
  assert.equal(textOffset(text, at(3, 1)), 7)
  assert.equal(textOffset(text, at(3, 5)), 7)
  assert.equal(textOffset(text, at(9, 1)), text.length)
})

test("a marker's selection is its range in UTF-16 offsets, clamped to the text", () => {
  const text = "😀ab\ncd"
  assert.deepEqual(markerSelection(text, marker([1, 2], [1, 3])), {start: 2, end: 3})
  assert.deepEqual(markerSelection(text, marker([1, 2], [2, 2])), {start: 2, end: 6})
  assert.deepEqual(markerSelection(text, marker([1, 2], [1, 2])), {start: 2, end: 2})
  assert.deepEqual(markerSelection(text, marker([4, 1], [4, 3])), {start: 7, end: 7})
})

const program = rel => {
  const page = readFileSync(new URL(rel, import.meta.url), "utf8")
  return parseJson(page.match(/<script type="application\/json" id="ui-live">(.*?)<\/script>/s)[1])
}
const EDITOR = program("../tests/golden/editor-page/editor.html")
const M_EDITOR = EDITOR.bindings.find(b => b.editor && b.editor.tab === true).messages
const M_DRAFT = EDITOR.bindings.find(b => b.initial).messages

test("a marker in the list is the IR's message with the IR's name of its severity and the place of its start", () => {
  assert.equal(markerText(M_EDITOR, marker([3, 5], [3, 9], "error", "unknown name `x`")), "Error at line 3, column 5: unknown name `x`")
  assert.equal(markerText(M_EDITOR, marker([12, 1], [12, 1], "warning", "unused")), "Warning at line 12, column 1: unused")
  assert.equal(markerText(M_EDITOR, marker([1, 1], [2, 1], "note", "a note")), "Note at line 1, column 1: a note")
  const german = {...M_EDITOR, error: ["Fehler"], marker: [{ph: "severity"}, " in Zeile ", {ph: "line"}, ": ", {ph: "message"}]}
  assert.equal(markerText(german, marker([3, 5], [3, 9], "error", "x")), "Fehler in Zeile 3: x")
  assert.throws(() => markerText({}, marker([1, 1], [1, 2])), /no message "error"/)
  assert.throws(() => markerText({error: ["Error"]}, marker([1, 1], [1, 2])), /no message "marker"/)
})

test("the note of a change under a draft is the IR's message filled with the field's label", () => {
  assert.deepEqual(M_DRAFT.changed, [{ph: "label"}, ": the text changed on the server since you began editing; your draft is kept"])
})

// A line of studio's source view, `{line, runs}`, its runs `{text, class}` with a class or null, as
// decodeAnswer decodes it: a run of no class has none.
const line = (...runs) => ({line: 1n, runs: runs.map(([text, cls]) => (cls === null ? {text} : {text, class: cls}))})
const run = (text, cls) => ({text, severity: null, class: cls})

test("lines of runs decode from studio's lines; a class is a lowercase name, any other none", () => {
  const given = [
    line(["type", "keyword"], [" ", null], ["Door", "type"], [" {", null]),
    line(["# 変数 😀", "comment"]),
    line(),
    line(["x", "Keyword"], ["y", "a b"], ["z", "attribute"]),
  ]
  assert.deepEqual(codeLines(given), [
    [{text: "type", class: "keyword"}, {text: " ", class: null}, {text: "Door", class: "type"}, {text: " {", class: null}],
    [{text: "# 変数 😀", class: "comment"}],
    [],
    [{text: "x", class: null}, {text: "y", class: null}, {text: "z", class: "attribute"}],
  ])
  assert.equal(codeText(codeLines(given)), "type Door {\n# 変数 😀\n\nxyz")
  assert.equal(codeLines(undefined), undefined)
  assert.deepEqual(codeLines([]), [])
  assert.equal(codeText([]), "")
  assert.throws(() => codeLines("x"), /the lines "x" are no list/)
  assert.throws(() => codeLines([{line: 1}]), /line 1: .* is no line of runs/)
  assert.throws(() => codeLines([{runs: [{class: "keyword"}]}]), /line 1 run 1: .* is no run/)
  assert.throws(() => codeLines([{runs: [{text: "a\nb"}]}]), /line 1 run 1: a run holds no line break/)
})

test("studio's runs decode by the answer's types, a class of null none", () => {
  const types = {
    SourceRun: {fields: [
      {name: "text", type: {kind: "named", name: "Text"}, required: true},
      {name: "class", type: {kind: "named", name: "Option", args: [{kind: "named", name: "Text"}]}, required: false},
    ]},
    SourceLine: {fields: [
      {name: "line", type: {kind: "named", name: "Natural"}, required: true},
      {name: "runs", type: {kind: "named", name: "List", args: [{kind: "named", name: "SourceRun"}]}, required: false, default: []},
    ]},
  }
  const decoded = decodeAnswer(types, "List<SourceLine>", parseJson('[{"line": 1, "runs": [{"text": "type", "class": "keyword"}, {"text": " ", "class": null}]}]'))
  assert.deepEqual(codeLines(decoded), [[{text: "type", class: "keyword"}, {text: " ", class: null}]])
  assert.throws(() => decodeAnswer(types, "List<SourceLine>", parseJson('[{"line": null, "runs": []}]')), ValueError)
})

test("given lines of runs, each line's segments take their runs' classes, cut where a mark begins or ends", () => {
  const classes = codeLines([line(["type", "keyword"], [" ", null], ["Door", "type"]), line(["  名前", "field"], [" : ", "punctuation"])])
  const lines = editorLines("type Door\n  名前 : ", [marker([1, 3], [2, 4], "warning")], classes)
  assert.deepEqual(lines.map(l => l.segments), [
    [run("ty", "keyword"), {text: "pe", severity: "warning", class: "keyword"}, warning(" "), {text: "Door", severity: "warning", class: "type"}, end("warning")],
    [{text: "  名", severity: "warning", class: "field"}, run("前", "field"), run(" : ", "punctuation")],
  ])
  // Without lines, no class.
  assert.deepEqual(editorLines("type", [], undefined)[0].segments, [plain("type")])
})

test("a line the person changed since the data shows plain until the data has it; a class of emoji and CJK counts code points", () => {
  const classes = codeLines([line(["let", "keyword"], [" ", null], ["😀", "name"]), line(["変数", "name"])])
  assert.deepEqual(editorLines("let 😀\n変数x", [], classes).map(l => l.segments), [
    [run("let", "keyword"), plain(" "), run("😀", "name")],
    [plain("変数x")],
  ])
  // A line past the data's lines is plain.
  assert.deepEqual(editorLines("let 😀\n変数\nnew", [], classes)[2].segments, [plain("new")])
  // A class spec may add later keeps its name; the theme shows it plain.
  assert.deepEqual(editorLines("a", [], codeLines([line(["a", "attribute"])]))[0].segments, [run("a", "attribute")])
})

test("a draft takes the data's text until the person edits it; after, a poll never overwrites it", () => {
  let s = {data: undefined, base: undefined, edited: false}
  // The data absent: nothing to take.
  assert.deepEqual(draftStep(s, {event: "data", text: undefined, draft: ""}), {state: s})
  // The first text, then a new one while untouched: the draft follows.
  let step = draftStep(s, {event: "data", text: "a", draft: ""})
  assert.deepEqual(step, {state: {data: "a", base: "a", edited: false}, take: "a"})
  step = draftStep(step.state, {event: "data", text: "b", draft: "a"})
  assert.deepEqual(step, {state: {data: "b", base: "b", edited: false}, take: "b"})
  // The person edits: a poll of the same or another text leaves the draft.
  s = draftStep(step.state, {event: "input", draft: "bx"}).state
  assert.deepEqual(s, {data: "b", base: "b", edited: true})
  assert.equal(draftChanged(s), false)
  step = draftStep(s, {event: "data", text: "b", draft: "bx"})
  assert.equal(step.take, undefined)
  assert.equal(draftChanged(step.state), false)
  step = draftStep(step.state, {event: "data", text: "c", draft: "bx"})
  assert.equal(step.take, undefined)
  assert.deepEqual(step.state, {data: "c", base: "b", edited: true})
  assert.equal(draftChanged(step.state), true, "the data changed under the draft")
  // The data back at the draft's start: no change to note, the draft still the person's.
  step = draftStep(step.state, {event: "data", text: "b", draft: "bx"})
  assert.equal(step.take, undefined)
  assert.equal(draftChanged(step.state), false)
  // The data comes to hold the draft: the draft follows the data again.
  step = draftStep(step.state, {event: "data", text: "bx", draft: "bx"})
  assert.deepEqual(step, {state: {data: "bx", base: "bx", edited: false}})
  step = draftStep(step.state, {event: "data", text: "d", draft: "bx"})
  assert.equal(step.take, "d")
})

test("a draft the person edits back to the data's text follows the data again; a text of another type fails", () => {
  let s = draftStep({data: undefined, base: undefined, edited: false}, {event: "data", text: "a", draft: ""}).state
  s = draftStep(s, {event: "input", draft: "ab"}).state
  s = draftStep(s, {event: "data", text: "c", draft: "ab"}).state
  assert.equal(draftChanged(s), true)
  s = draftStep(s, {event: "input", draft: "c"}).state
  assert.deepEqual(s, {data: "c", base: "c", edited: false})
  assert.equal(draftChanged(s), false)
  assert.equal(draftStep(s, {event: "data", text: "e", draft: "c"}).take, "e")
  assert.throws(() => draftStep(s, {event: "data", text: 7, draft: "c"}), /the first text 7 of a draft is no text/)
  assert.throws(() => draftStep(s, {event: "blur"}), /a draft takes no step "blur"/)
})

test("Tab indents with spaces to the next multiple of four columns, counted in code points", () => {
  assert.equal(indentation("", 0), "    ")
  assert.equal(indentation("ab", 2), "  ")
  assert.equal(indentation("abcd", 4), "    ")
  assert.equal(indentation("x\n😀", 4), "   ")
  assert.equal(indentation("x\n  y", 4), "  ")
  assert.equal(indentation("x\n\tz", 3), "   ")
})
