systems 2

/// A screen of the interface in a terminal (records/terminal-design.md).
///
/// This file holds the characters: how many cells a text takes, what of a text is shown, and how
/// words fill rows. `rows.spec` draws the elements, `keys.spec` reads the keyboard and `screen.spec`
/// holds the screen.
package entaxis-ui-terminal;

/// How a part of a row looks. The colours are the terminal's own, so the reader's choice holds.
enum Look { Plain, Strong, Muted, Ok, Info, Warn, Error }

/// A part of a row with one look.
struct Span {
    text: String;
    look: Look;
    /// The address of the control this is a part of, "" for none. A focused control is shown in
    /// reverse video.
    control: String;
    /// Whether this is the cell where the next character goes.
    cursor: Bool;
}

/// One row. `moves` says whether it belongs to the region that scrolls, and `part` is the address
/// of the control whose part it is besides the control itself: the text of an open disclosure, the
/// help of a field. Those rows come into view with the control.
struct Line {
    spans: List<Span>;
    moves: Bool;
    part: String;
}

/// Rows as they fill: the full ones, the one in work and its cells.
struct Filling {
    full: List<List<Span>>;
    row: List<Span>;
    cells: Int;
}

/// The cells of a text: two for the wide East Asian ranges and for emoji, none for a combining
/// mark, a joiner or a variation selector, one for every other character.
fn width(text: String) -> Int {
    len(text)
        + len(
            regex_replace(
                text,
                "[^\u{1100}-\u{115f}\u{231a}\u{231b}\u{23e9}-\u{23ec}\u{23f0}\u{23f3}\u{25fd}\u{25fe}\u{2614}\u{2615}\u{2648}-\u{2653}\u{267f}\u{2693}\u{26a1}\u{26aa}\u{26ab}\u{26bd}\u{26be}\u{26c4}\u{26c5}\u{26ce}\u{26d4}\u{26ea}\u{26f2}\u{26f3}\u{26f5}\u{26fa}\u{26fd}\u{2705}\u{270a}\u{270b}\u{2728}\u{274c}\u{274e}\u{2753}-\u{2755}\u{2757}\u{2795}-\u{2797}\u{27b0}\u{27bf}\u{2b1b}\u{2b1c}\u{2b50}\u{2b55}\u{2e80}-\u{303e}\u{3041}-\u{33ff}\u{3400}-\u{4dbf}\u{4e00}-\u{a4cf}\u{a960}-\u{a97c}\u{ac00}-\u{d7a3}\u{f900}-\u{faff}\u{fe30}-\u{fe6f}\u{ff00}-\u{ff60}\u{ffe0}-\u{ffe6}\u{1f004}\u{1f0cf}\u{1f18e}\u{1f191}-\u{1f19a}\u{1f200}-\u{1f265}\u{1f300}-\u{1f64f}\u{1f680}-\u{1f6ff}\u{1f7e0}-\u{1f7eb}\u{1f900}-\u{1f9ff}\u{1fa70}-\u{1faff}\u{20000}-\u{3fffd}]+",
                "",
            ),
        )
        - len(
            regex_replace(
                text,
                "[^\u{300}-\u{36f}\u{483}-\u{489}\u{591}-\u{5bd}\u{610}-\u{61a}\u{64b}-\u{65f}\u{93c}\u{941}-\u{948}\u{94d}\u{e31}\u{e34}-\u{e3a}\u{e47}-\u{e4e}\u{1ab0}-\u{1aff}\u{1dc0}-\u{1dff}\u{200b}-\u{200d}\u{20d0}-\u{20ff}\u{302a}-\u{302d}\u{3099}\u{309a}\u{fe00}-\u{fe0f}\u{fe20}-\u{fe2f}\u{feff}\u{e0100}-\u{e01ef}]+",
                "",
            ),
        )
}

/// A text without a character that commands a terminal or changes the direction of a line: each
/// is shown as U+FFFD. A line break stays.
fn clean(text: String) -> String {
    regex_replace(
        text,
        "[\u{0}-\u{9}\u{b}-\u{1f}\u{7f}-\u{9f}\u{61c}\u{200e}\u{200f}\u{2028}-\u{202e}\u{2066}-\u{2069}]",
        "\u{fffd}",
    )
}

/// A text as one line of words: a line break or a tab is a blank.
fn oneLine(text: String) -> String {
    clean(regex_replace(text, "[ \t\r\n]+", " "))
}

fn span(text: String, look: Look) -> Span {
    Span {text: text, look: look, control: "", cursor: false}
}

/// The same span as a part of a control.
fn owned(s: Span, control: String) -> Span {
    Span {text: s.text, look: s.look, control: control, cursor: s.cursor}
}

fn line(spans: List<Span>) -> Line {
    Line {spans: spans, moves: false, part: ""}
}

/// Rows as parts of a control. A row that is a part of a control within it stays that one's.
fn parts(lines: List<Line>, control: String) -> List<Line> {
    map(
        lines,
        |l| Line {spans: l.spans, moves: l.moves, part: if l.part == "" { control } else { l.part }},
    )
}

fn cellsOf(spans: List<Span>) -> Int {
    sum(map(spans, |s| width(s.text)))
}

/// The widest of the rows.
fn widest(lines: List<Line>) -> Int {
    max(append(map(lines, |l| cellsOf(l.spans)), 0))
}

/// A row with one more span, joined to the last one when both look the same.
fn push(row: List<Span>, s: Span) -> List<Span> {
    if len(row) > 0 && row[len(row) - 1].look == s.look && row[len(row) - 1].control == s.control
        && row[len(row) - 1].cursor == s.cursor {
        append(
            slice(row, 0, len(row) - 1),
            Span {
                text: row[len(row) - 1].text + s.text,
                look: s.look,
                control: s.control,
                cursor: s.cursor,
            },
        )
    } else {
        append(row, s)
    }
}

fn pushAll(row: List<Span>, spans: List<Span>) -> List<Span> {
    fold(spans, row, |r, s| push(r, s))
}

/// The words of a text of several looks. Two spans without a blank between them are one word.
fn words(spans: List<Span>) -> List<List<Span>> {
    let first: List<List<Span>> = [[]];
    let all = fold(
        spans,
        first,
        |found, s| {
            let pieces = split(s.text, " ");
            fold(
                range(len(pieces)),
                found,
                |a, i| {
                    let part = Span {
                        text: pieces[i],
                        look: s.look,
                        control: s.control,
                        cursor: s.cursor,
                    };
                    if i > 0 { append(a, [part]) }
                    else { append(slice(a, 0, len(a) - 1), append(a[len(a) - 1], part)) }
                },
            )
        },
    );
    filter(map(all, |word| filter(word, |s| s.text != "")), |word| len(word) > 0)
}

/// Every character in turn, a row ending where the next one has no room or at a line break.
fn pour(spans: List<Span>, room: Int) -> List<List<Span>> {
    let start: Filling = Filling {full: [], row: [], cells: 0};
    let done = fold(
        spans,
        start,
        |f, s| fold(
            split(s.text, ""),
            f,
            |g, c| {
                let n = width(c);
                let one = Span {text: c, look: s.look, control: s.control, cursor: s.cursor};
                if c == "\n" {
                    Filling {full: append(g.full, g.row), row: [], cells: 0}
                } else if g.cells + n > room && g.cells > 0 {
                    Filling {full: append(g.full, g.row), row: [one], cells: n}
                } else {
                    Filling {full: g.full, row: push(g.row, one), cells: g.cells + n}
                }
            },
        ),
    );
    append(done.full, done.row)
}

/// Words in rows of at most `room` cells. A word that is longer than a row goes on in the next.
fn fill(spans: List<Span>, room: Int) -> List<List<Span>> {
    let start: Filling = Filling {full: [], row: [], cells: 0};
    let done = fold(
        words(spans),
        start,
        |f, word| {
            let n = cellsOf(word);
            if len(f.row) > 0 && f.cells + 1 + n <= room {
                let before = f.row[len(f.row) - 1];
                let same = before.look == word[0].look && before.control == word[0].control;
                let blank = if same { owned(span(" ", before.look), before.control) }
                    else { span(" ", Look.Plain) };
                Filling {
                    full: f.full,
                    row: pushAll(push(f.row, blank), word),
                    cells: f.cells + 1 + n,
                }
            } else {
                let full = if len(f.row) > 0 { append(f.full, f.row) } else { f.full };
                if n <= room {
                    Filling {full: full, row: pushAll([], word), cells: n}
                } else {
                    let cut = pour(word, room);
                    Filling {
                        full: flatten([full, slice(cut, 0, len(cut) - 1)]),
                        row: cut[len(cut) - 1],
                        cells: cellsOf(cut[len(cut) - 1]),
                    }
                }
            }
        },
    );
    if len(done.row) > 0 { append(done.full, done.row) } else { done.full }
}

/// A text of one look in rows.
fn wrapText(text: String, look: Look, room: Int) -> List<Line> {
    map(fill([span(oneLine(text), look)], room), |r| line(r))
}

/// Blanks up to a column.
fn upTo(spans: List<Span>, column: Int) -> List<Span> {
    let missing = column - cellsOf(spans);
    if missing > 0 { push(spans, span(join_with(map(range(missing), |i| " "), ""), Look.Plain)) }
    else { spans }
}

/// Rows behind a mark: `first` before the first row, `rest` before each other one.
fn behind(first: List<Span>, rest: String, lines: List<Line>) -> List<Line> {
    map(
        range(len(lines)),
        |i| Line {
            spans: pushAll(if i == 0 && len(first) > 0 { first } else { [span(rest, Look.Plain)] }, lines[i].spans),
            moves: lines[i].moves,
            part: lines[i].part,
        },
    )
}

/// Two blocks beside each other, the second from the column `at` on.
fn beside(left: List<Line>, at: Int, right: List<Line>) -> List<Line> {
    map(
        range(max([len(left), len(right)])),
        |i| {
            let l = if i < len(left) { left[i] } else { line([]) };
            if i < len(right) && len(right[i].spans) > 0 {
                Line {
                    spans: pushAll(upTo(l.spans, at), right[i].spans),
                    moves: l.moves || right[i].moves,
                    part: if l.part == "" { right[i].part } else { l.part },
                }
            } else {
                l
            }
        },
    )
}
