spec 0.3

// The markers and the lines of code of a code editor and a code view
// (records/console-design.md D129 to D136), in the shapes entaxis-studio
// answers them (its schema studio-data/1 and ui/studio.spec, branch model2):
// a marker is studio's diagnostic of spec's, its place studio's `place`
// with its line and column, and a line of code studio's line of runs cut at
// the offsets of `spec tokens --json`. A CodeEditor and a CodeView
// (semantics.spec) bind a live list of each (Element.markers, Element.lines,
// ir.spec) and draw them without touching a draft. A type of the same
// fields fits each, its other fields unread (D134).
package ui;

// The range of a marker: from a line and column up to an end line and end
// column, excluded, each counted from 1, the columns in Unicode code points
// from the start of the line, as spec places a diagnostic (D130): studio's
// `at` of a place, by spec's line_col of its byte span's two ends.
#[seq(10)]
#[rules([
self.line >= spec01::natural(1),
self.column >= spec01::natural(1),
self.endLine >= spec01::natural(1),
self.endColumn >= spec01::natural(1),
self.line < self.endLine || self.line == self.endLine && self.column <= self.endColumn
])]
struct MarkerRange {
    line: Natural;
    column: Natural;
    endLine: Natural;
    endColumn: Natural;
}

// The place of a marker: the file it lies in and, when that file could be
// read, its range; studio's `place`, whose byte span and text stay unread.
#[seq(11)]
struct MarkerSpan {
    file: String;
    at: MarkerRange?;
}

// A marker: a check's finding, its severity, `error`, `warning` or `note`
// as spec writes them (contracts §8), its message and its place; studio's
// diagnostic, whose code and rendering stay unread. A marker without a
// place, without a range, or in another file than the one an editor or a
// view names, is not drawn (D134).
#[seq(12)]
#[rules([
self.severity == "error" || self.severity == "warning" || self.severity == "note"
])]
struct Marker {
    severity: String;
    message: String;
    span: MarkerSpan?;
}

// A run of a line of code: its text and its highlight class, one of spec's
// (`spec tokens --json`, spec_syntax::Class: keyword, type, field, state,
// event, instance, call, text, number, comment, operator, punctuation,
// name), none for the text between two tokens. A class the theme has no
// color of, also one spec adds later, shows as plain code (D135).
#[seq(13)]
struct CodeRun {
    text: String;
    class: String?;
}

// A line of code, its runs in order; studio's line of runs, whose number
// stays unread: the lines are numbered by their position from 1.
#[seq(14)]
struct CodeLine {
    runs: List<CodeRun>;
}
