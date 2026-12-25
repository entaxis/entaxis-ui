systems 2

/// The elements of a screen as rows of cells, and what of them a person can reach.
package entaxis-ui-terminal;
use ui;

/// What the person has done to a screen, by the address of the element.
struct View {
    /// The control that has the focus, "" before a person moves it.
    focus: String;
    /// Where the next character goes in the focused field, absent for its end.
    cursor: Int?;
    /// The text of each field a person has edited, `true` or `false` of a checkbox and the value
    /// a choice has.
    drafts: Map<String, String>;
    /// The disclosures that are open.
    open: Map<String, Bool>;
    /// The chosen tab of each set of tabs.
    tabs: Map<String, String>;
    /// The time of the drawing, in milliseconds since 1970 in UTC.
    now: Int;
    /// When the screen first held an answer of each time, by the time as a text. An age counts on
    /// from there, by the clock of the service that answered.
    heard: Map<String, Int>;
}

/// A control that takes the focus.
struct Stop {
    address: String;
    node: ui::Instance;
    /// The address of the choice or of the set of tabs that holds it, "" for another control.
    owner: String;
    /// What the form it is in sends.
    submit: ui::ResolvedAction?;
    /// Whether its form needs a value of it and has none.
    missing: Bool;
}

fn address(n: ui::Instance) -> String {
    join_with(map(n.path, |p| pointer_escape(p)), "/")
}

/// The controls with a text that a person types.
fn typed(n: ui::Instance) -> Bool {
    n.control == ui::Control.TextField || n.control == ui::Control.NaturalField
        || n.control == ui::Control.IntegerField || n.control == ui::Control.DecimalField
        || n.control == ui::Control.DurationField
}

fn pressed(n: ui::Instance) -> Bool {
    n.kind == ui::InstanceKind.Button || n.control == ui::Control.ActionButton
        || n.control == ui::Control.SubmitButton
}

/// The text of a control as the person left it, else its first one.
fn draftOf(n: ui::Instance, v: View) -> String {
    let first = default(n.initial, if n.control == ui::Control.Checkbox { "false" } else { "" });
    default(v.drafts[address(n)], first)
}

/// The action of a form that is submitted.
fn submission(n: ui::Instance, outer: ui::ResolvedAction?) -> ui::ResolvedAction? {
    if n.control == ui::Control.Form { find(n.actions, |e| e.event == ui::UiEvent.Submit) }
    else { outer }
}

/// The action of a button: its own, or that of its form.
fn actionOf(n: ui::Instance, submit: ui::ResolvedAction?) -> ui::ResolvedAction? {
    if n.control == ui::Control.SubmitButton { submit }
    else { find(n.actions, |e| e.event == ui::UiEvent.Press) }
}

fn chosenTab(n: ui::Instance, v: View) -> String {
    let all = map(n.children, |c| address(c));
    let chosen = default(v.tabs[address(n)], all[0]);
    if contains(all, chosen) { chosen } else { all[0] }
}

/// The parts of a disclosure below its label.
fn body(n: ui::Instance) -> List<ui::Instance> {
    filter(n.children, |c| c.control != ui::Control.Summary)
}

/// The children that show: a closed disclosure has none, and of tabs it is the chosen one.
fn showing(n: ui::Instance, v: View) -> List<ui::Instance> {
    if n.control == ui::Control.Disclosure {
        if default(v.open[address(n)], false) { body(n) } else { [] }
    } else if n.control == ui::Control.Tabs {
        filter(n.children, |c| address(c) == chosenTab(n, v))
    } else {
        n.children
    }
}

/// The controls of a screen in the order the focus takes them.
fn stops(n: ui::Instance, v: View, outer: ui::ResolvedAction?) -> List<Stop> {
    let submit = submission(n, outer);
    let here = address(n);
    let missing = n.required && trim(draftOf(n, v)) == "";
    let own: List<Stop> = if !n.available {
        []
    } else if typed(n) || pressed(n) || n.control == ui::Control.Checkbox
        || n.control == ui::Control.Disclosure {
        [Stop {address: here, node: n, owner: "", submit: submit, missing: missing}]
    } else if n.control == ui::Control.Tabs {
        map(
            n.children,
            |c| Stop {address: address(c), node: c, owner: here, submit: submit, missing: false},
        )
    } else if n.control == ui::Control.Choice {
        map(
            filter(n.children, |c| c.available),
            |c| Stop {address: address(c), node: c, owner: here, submit: submit, missing: missing},
        )
    } else {
        []
    };
    if n.control == ui::Control.Choice { own }
    else { flatten([own, flatten(map(showing(n, v), |c| stops(c, v, submit)))]) }
}

/// The actions of everything that shows.
fn offered(n: ui::Instance, v: View) -> List<ui::ResolvedAction> {
    flatten([
        if n.available { n.actions } else { [] },
        flatten(map(showing(n, v), |c| offered(c, v))),
    ])
}

/// What of a screen has no form here: the class of the refusal, the element and its address. One
/// region scrolls, so a second Scroll is refused.
fn unshown(n: ui::Instance) -> List<String> {
    let scrolls = regions(n);
    flatten([
        refusals(n),
        map(
            slice(scrolls, 1, len(scrolls)),
            |at| "ui-unsupported: a second Scroll at " + at,
        ),
    ])
}

fn regions(n: ui::Instance) -> List<String> {
    let own = if n.kind == ui::InstanceKind.Scroll { [address(n)] } else { [] };
    flatten([own, flatten(map(n.children, |c| regions(c)))])
}

fn refusals(n: ui::Instance) -> List<String> {
    let at = " at " + address(n);
    let kind = match n.kind {
        ui::InstanceKind.Image | ui::InstanceKind.Ring | ui::InstanceKind.RingPart
            | ui::InstanceKind.Strip | ui::InstanceKind.Graph | ui::InstanceKind.Host => ["ui-inexpressible: " + str(n.kind) + at],
        ui::InstanceKind.Stack => ["ui-unsupported: " + str(n.kind) + at],
        _ => [],
    };
    let control = if n.control == ui::Control.Dialog || n.control == ui::Control.Menu
        || n.control == ui::Control.CodeEditor || n.control == ui::Control.OptionalField
        || n.control == ui::Control.ListField || n.control == ui::Control.MapField
        || n.control == ui::Control.Filtered || n.control == ui::Control.Filter
        || n.control == ui::Control.FilterCount || n.control == ui::Control.CopyButton { ["ui-unsupported: " + str(n.control) + at] }
        else { [] };
    let change = if any(n.actions, |e| e.event == ui::UiEvent.Change) {
        ["ui-unsupported: a Change event" + at]
    } else {
        []
    };
    let page = present(n.destination) || present(n.href) || any(n.content, |r| present(r.href));
    let link = if page { ["ui-out-of-scope: a link to a page" + at] } else { [] };
    flatten([kind, control, change, link, flatten(map(n.children, |c| refusals(c)))])
}

fn lookOf(n: ui::Instance) -> Look {
    if n.tone == "ok" { Look.Ok }
    else if n.tone == "info" { Look.Info }
    else if n.tone == "warn" { Look.Warn }
    else if n.tone == "error" { Look.Error }
    else if heading(n) || n.kind == ui::InstanceKind.HeaderCell
        || n.kind == ui::InstanceKind.DescriptionTerm { Look.Strong }
    else { Look.Plain }
}

fn heading(n: ui::Instance) -> Bool {
    n.kind == ui::InstanceKind.Heading || n.role == ui::Role.Heading || n.role == ui::Role.Subheading
}

/// The text of an element: its runs, a code between backquotes and an outside address after the
/// text of its link.
fn content(n: ui::Instance, look: Look) -> List<Span> {
    if len(n.content) == 0 { [span(oneLine(default(n.text, "")), look)] }
    else {
        map(
            n.content,
            |r| {
                let text = oneLine(r.text);
                let strong = r.inline == ui::InlineForm.Strong || r.inline == ui::InlineForm.Emphasis;
                span(
                    if r.inline == ui::InlineForm.Code { "`" + text + "`" }
                    else if present(r.external) { text + " <" + default(r.external, "") + ">" }
                    else { text },
                    if strong && look == Look.Plain { Look.Strong } else { look },
                )
            },
        )
    }
}

fn plain(n: ui::Instance) -> String {
    join_with(map(content(n, Look.Plain), |s| s.text), "")
}

/// Every text below an element, for the label a disclosure has as its Summary.
fn texts(n: ui::Instance) -> String {
    let own = trim(plain(n));
    let below = filter(map(n.children, |c| texts(c)), |t| t != "");
    join_with(if own == "" { below } else { flatten([[own], below]) }, " ")
}

/// Rows of one element at a width.
fn rows(n: ui::Instance, room: Int, v: View, outer: ui::ResolvedAction?) -> List<Line> {
    let submit = submission(n, outer);
    if typed(n) { fieldRows(n, room, v) }
    else if pressed(n) { buttonRows(n, room, submit) }
    else if n.control == ui::Control.Checkbox { markRows(n, room, draftOf(n, v) == "true") }
    else if n.control == ui::Control.Disclosure { disclosureRows(n, room, v, submit) }
    else if n.control == ui::Control.Tabs { tabRows(n, room, v, submit) }
    else if n.control == ui::Control.Choice {
        let value = draftOf(n, v);
        let label = nameOf(n);
        hung(
            [span(label, Look.Plain)],
            row(
                map(
                    n.children,
                    |c| markRows(
                        c,
                        max([2, room - 2]),
                        value != "" && value == default(c.value, plain(c)),
                    ),
                ),
                within(width(label), room),
            ),
            room,
        )
    }
    else if n.role == ui::Role.Meter { meterRows(n, room) }
    else if n.role == ui::Role.Code {
        flatten(
            map(
                split(plainCode(n), "\n"),
                |l| map(pour([span(clean(l), lookOf(n))], room), |r| line(r)),
            ),
        )
    }
    else {
        match n.kind {
            ui::InstanceKind.Row => row(map(n.children, |c| rows(c, room, v, submit)), room),
            ui::InstanceKind.Scroll => map(
                column(n.children, room, v, submit),
                |l| Line {spans: l.spans, moves: true, part: l.part},
            ),
            ui::InstanceKind.UnorderedList => flatten(
                map(
                    n.children,
                    |c| marked([span("- ", Look.Plain)], "  ", rows(c, inside(room, 2), v, submit), room),
                ),
            ),
            ui::InstanceKind.OrderedList => {
                let at = len(str(len(n.children))) + 2;
                flatten(
                    map(
                        range(len(n.children)),
                        |i| marked(
                            upTo([span(str(i + 1) + ". ", Look.Plain)], at),
                            join_with(map(range(at), |j| " "), ""),
                            rows(n.children[i], inside(room, at), v, submit),
                            room,
                        ),
                    ),
                )
            },
            ui::InstanceKind.Quote => marked(
                [span("| ", Look.Plain)],
                "| ",
                textRows(n, inside(room, 2), v, submit),
                room,
            ),
            ui::InstanceKind.Table => tableRows(n, room),
            ui::InstanceKind.BarList => barRows(n, room),
            ui::InstanceKind.Line => pastRows(n, room),
            ui::InstanceKind.Time => map(
                fill([span(timeText(n, v), lookOf(n))], room),
                |r| line(r),
            ),
            ui::InstanceKind.DescriptionGroup => {
                let terms = filter(n.children, |c| c.kind == ui::InstanceKind.DescriptionTerm);
                let label = join_with(map(terms, |c| plain(c)), ", ") + ": ";
                let details = filter(n.children, |c| c.kind != ui::InstanceKind.DescriptionTerm);
                hung(
                    [span(label, Look.Strong)],
                    column(details, within(width(label), room), v, submit),
                    room,
                )
            },
            _ => textRows(n, room, v, submit),
        }
    }
}

/// An element of text and what it holds, a tone's text between brackets.
fn textRows(
    n: ui::Instance,
    room: Int,
    v: View,
    submit: ui::ResolvedAction?,
) -> List<Line> {
    let look = lookOf(n);
    let text = content(n, look);
    let marked = if present(n.tone) { flatten([[span("[", look)], text, [span("]", look)]]) }
        else { text };
    let address = if present(n.external) {
        [span(" <" + default(n.external, "") + ">", Look.Plain)]
    } else {
        []
    };
    let own = if plain(n) == "" { [] }
        else { map(fill(flatten([marked, address]), room), |r| line(r)) };
    flatten([own, column(n.children, room, v, submit)])
}

/// The text of a code with its line breaks, a tab as four blanks.
fn plainCode(n: ui::Instance) -> String {
    let text = if len(n.content) > 0 { join_with(map(n.content, |r| r.text), "") }
        else { default(n.text, "") };
    regex_replace(regex_replace(text, "\r\n?", "\n"), "\t", "    ")
}

/// Whether a blank row sets an element apart from what is above it: a heading, a table, a list of
/// bars and a form, also as the first part of a group.
fn begins(n: ui::Instance) -> Bool {
    heading(n) || n.kind == ui::InstanceKind.Table || n.kind == ui::InstanceKind.BarList
        || n.control == ui::Control.Form
        || (n.kind == ui::InstanceKind.Column || n.kind == ui::InstanceKind.Group)
        && n.control != ui::Control.Disclosure && len(n.children) > 0 && begins(n.children[0])
}

fn column(
    children: List<ui::Instance>,
    room: Int,
    v: View,
    submit: ui::ResolvedAction?,
) -> List<Line> {
    let none: List<Line> = [];
    fold(
        children,
        none,
        |above, c| {
            let own = rows(c, max([2, room]), v, submit);
            let apart = if len(above) > 0 && len(own) > 0 && begins(c) { [line([])] } else { [] };
            flatten([above, apart, own])
        },
    )
}

/// Blocks as they stand beside each other: the rows that are full and those of the band in work.
struct Band {
    full: List<Line>;
    open: List<Line>;
    cells: Int;
}

/// Blocks beside each other, two cells apart. One that has no room begins a new band.
fn row(blocks: List<List<Line>>, room: Int) -> List<Line> {
    let start: Band = Band {full: [], open: [], cells: 0};
    let done = fold(
        filter(blocks, |b| len(b) > 0),
        start,
        |f, b| {
            let n = widest(b);
            if len(f.open) == 0 {
                Band {full: f.full, open: b, cells: n}
            } else if f.cells + 2 + n <= room {
                Band {full: f.full, open: beside(f.open, f.cells + 2, b), cells: f.cells + 2 + n}
            } else {
                Band {full: flatten([f.full, f.open]), open: b, cells: n}
            }
        },
    );
    flatten([done.full, done.open])
}

/// The cells that rows have behind a mark of so many cells. With less than 8 left they take the
/// whole width, so that a deep tree never runs over the edge.
fn inside(room: Int, mark: Int) -> Int {
    if room - mark < 8 { room } else { room - mark }
}

/// Rows behind a mark, or below it where `inside` leaves them the whole width.
fn marked(mark: List<Span>, rest: String, lines: List<Line>, room: Int) -> List<Line> {
    if inside(room, width(rest)) < room { behind(mark, rest, lines) }
    else if len(mark) == 0 { lines }
    else { flatten([[line(mark)], lines]) }
}

/// The cells that rows have beside a label, or below it when the label takes over half of the
/// width.
fn within(label: Int, room: Int) -> Int {
    if label * 2 > room { inside(room, 2) } else { room - label }
}

/// Rows beside a label, or below it as `within` says.
fn hung(label: List<Span>, lines: List<Line>, room: Int) -> List<Line> {
    let n = cellsOf(label);
    if n * 2 > room {
        flatten([map(fill(label, room), |r| line(r)), marked([], "  ", lines, room)])
    } else if len(lines) == 0 {
        [line(label)]
    } else {
        behind(label, join_with(map(range(n), |i| " "), ""), lines)
    }
}

/// `Name: ` of a field or a choice, with `*` after the name of one its form needs.
fn nameOf(n: ui::Instance) -> String {
    oneLine(n.name) + (if n.required { "*" } else { "" }) + ": "
}

/// `Name: text`. A field shows one row, or the number its `rows` says, and of a longer text the
/// rows around the cursor.
fn fieldRows(n: ui::Instance, room: Int, v: View) -> List<Line> {
    let label = nameOf(n);
    let several = present(n.rows);
    let draft = clean(if several { draftOf(n, v) } else { oneLine(draftOf(n, v)) });
    let focused = v.focus == address(n);
    let at = min([default(v.cursor, len(draft)), len(draft)]);
    let under = slice(draft, at, at + 1);
    let rest = if under == "\n" { slice(draft, at, len(draft)) }
        else { slice(draft, at + 1, len(draft)) };
    let cell = Span {
        text: if under == "" || under == "\n" { " " } else { under },
        look: Look.Plain,
        control: "",
        cursor: true,
    };
    let text = if focused {
        [span(slice(draft, 0, at), Look.Plain), cell, span(rest, Look.Plain)]
    } else {
        [span(draft, Look.Plain)]
    };
    let all = map(pour(text, within(width(label), room)), |r| line(r));
    let most = default(n.rows, 1);
    let cursorAt = max(
        append(
            filter(range(len(all)), |i| any(all[i].spans, |s| s.cursor)),
            0,
        ),
    );
    let from = max([0, cursorAt - most + 1]);
    let help = content(n, Look.Muted);
    flatten([
        hung([span(label, Look.Plain)], slice(all, from, min([len(all), from + most])), room),
        parts(
            marked([], "  ", map(fill(help, inside(room, 2)), |r| line(r)), room),
            address(n),
        ),
    ])
}

/// `[ Save  s ]`: the text of a button and the key that takes its action.
fn buttonRows(n: ui::Instance, room: Int, submit: ui::ResolvedAction?) -> List<Line> {
    let text = trim(plain(n));
    let action = actionOf(n, submit);
    let stroke = if action != null { default(action.stroke, "") } else { "" };
    let label = "[ " + (if text == "" { oneLine(n.name) } else { text })
        + (if stroke == "" { "" } else { "  " + stroke }) + " ]";
    let whole = owned(
        span(label, if n.available { lookOf(n) } else { Look.Muted }),
        address(n),
    );
    if width(label) <= room { [line([whole])] } else { map(fill([whole], room), |r| line(r)) }
}

/// `[x] text` of a checkbox, `(x) text` of an option.
fn markRows(n: ui::Instance, room: Int, on: Bool) -> List<Line> {
    let mark = if n.control == ui::Control.Checkbox {
        if on { "[x] " } else { "[ ] " }
    } else {
        if on { "(x) " } else { "( ) " }
    };
    let look = if n.available { lookOf(n) } else { Look.Muted };
    let text = map(content(n, look), |s| owned(s, address(n)));
    behind(
        [owned(span(mark, look), address(n))],
        "    ",
        map(fill(text, max([2, room - 4])), |r| line(r)),
    )
}

/// `> label`, and `v label` over its parts while it is open.
fn disclosureRows(
    n: ui::Instance,
    room: Int,
    v: View,
    submit: ui::ResolvedAction?,
) -> List<Line> {
    let open = default(v.open[address(n)], false);
    let summary = filter(n.children, |c| c.control == ui::Control.Summary);
    let label = if len(summary) > 0 { join_with(map(summary, |s| texts(s)), " ") }
        else { oneLine(n.name) };
    let mark = owned(span(if open { "v " } else { "> " }, Look.Plain), address(n));
    flatten([
        behind(
            [mark],
            "  ",
            map(
                fill([owned(span(label, Look.Plain), address(n))], max([2, room - 2])),
                |r| line(r),
            ),
        ),
        parts(
            marked([], "  ", column(showing(n, v), inside(room, 2), v, submit), room),
            address(n),
        ),
    ])
}

/// The names of the tabs, the chosen one between brackets, over what it holds.
fn tabRows(n: ui::Instance, room: Int, v: View, submit: ui::ResolvedAction?) -> List<Line> {
    let chosen = chosenTab(n, v);
    let names = map(
        n.children,
        |c| {
            let on = address(c) == chosen;
            let text = if on { "[" + oneLine(c.name) + "]" } else { " " + oneLine(c.name) + " " };
            [line([owned(span(text, if on { Look.Strong } else { Look.Plain }), address(c))])]
        },
    );
    let inside = flatten(map(showing(n, v), |c| c.children));
    flatten([row(names, room), column(inside, room, v, submit)])
}

/// A share in ten blocks.
fn blocks(share: Number, cells: Int) -> String {
    let on = min([cells, max([0, floor(share * cells + 0.5)])]);
    join_with(map(range(cells), |i| if i < on { "█" } else { "░" }), "")
}

fn number(text: String?, other: Number) -> Number {
    default(parse_number(default(text, "")), other)
}

/// A number or a duration as a number, a duration in milliseconds.
fn measure(text: String) -> Number {
    let digits = regex_replace(text, "m?s$", "");
    number(digits, 0) * (if digits + "s" == text { 1000 } else { 1 })
}

/// The past of a figure: its first value, the direction and its last value. Nothing when no point
/// has a value.
fn pastRows(n: ui::Instance, room: Int) -> List<Line> {
    let known = map(filter(n.points, |p| present(p.value)), |p| default(p.value, ""));
    if len(known) == 0 { [] }
    else {
        let last = known[len(known) - 1];
        let more = measure(last) - measure(known[0]);
        let way = if more > 0 { " ↗ " } else if more < 0 { " ↘ " } else { " → " };
        map(fill([span(known[0] + way + last, Look.Plain)], room), |r| line(r))
    }
}

/// How long something took, as its two largest units, the smaller one whole. What still runs shows
/// its whole seconds; what ended also its milliseconds below a second and its tenths below ten.
/// The page says it by the same rule (writers/ui-web/src/time.rs), and the cases are the same.
fn spanText(ms: Int, runs: Bool) -> String {
    let seconds = idiv(ms, 1000);
    let minutes = idiv(seconds, 60);
    let hours = idiv(minutes, 60);
    let tenths = irem(idiv(ms, 100), 10);
    if !runs && ms < 1000 { str(ms) + " ms" }
    else if !runs && ms < 10000 && tenths > 0 { str(seconds) + "." + str(tenths) + " s" }
    else if seconds < 60 { str(seconds) + " s" }
    else if minutes < 60 { str(minutes) + " min " + str(irem(seconds, 60)) + " s" }
    else if hours < 24 { str(hours) + " h " + str(irem(minutes, 60)) + " min" }
    else { str(idiv(hours, 24)) + " d " + str(irem(hours, 24)) + " h" }
}

examples spanText {
    case(0, false) => "0 ms";
    case(0, true) => "0 s";
    case(999, false) => "999 ms";
    case(999, true) => "0 s";
    case(1099, false) => "1 s";
    case(3899, false) => "3.8 s";
    case(3899, true) => "3 s";
    case(9999, false) => "9.9 s";
    case(10900, false) => "10 s";
    case(59999, true) => "59 s";
    case(60000, false) => "1 min 0 s";
    case(3599999, true) => "59 min 59 s";
    case(3600000, true) => "1 h 0 min";
    case(86399999, false) => "23 h 59 min";
    case(86400000, true) => "1 d 0 h";
}

/// A number of at least two digits.
fn two(n: Int) -> String {
    if n < 10 { "0" + str(n) } else { str(n) }
}

/// The date of a day, counted from 1 January 1970. The years here begin in March, so a leap day is
/// the last of its year.
fn dateText(day: Int) -> String {
    let d = day + 719468;
    let era = idiv(d, 146097);
    let inEra = irem(d, 146097);
    let years = idiv(inEra - idiv(inEra, 1460) + idiv(inEra, 36524) - idiv(inEra, 146096), 365);
    let inYear = inEra - (365 * years + idiv(years, 4) - idiv(years, 100));
    let month = idiv(5 * inYear + 2, 153);
    let year = 400 * era + years + (if month < 10 { 0 } else { 1 });
    str(year) + "-" + two(if month < 10 { month + 3 } else { month - 9 }) + "-"
        + two(inYear - idiv(153 * month + 2, 5) + 1)
}

examples dateText {
    case(0) => "1970-01-01";
    case(789) => "1972-02-29";
    case(11016) => "2000-02-29";
    case(11017) => "2000-03-01";
    case(20809) => "2026-12-22";
    case(20819) => "2027-01-01";
}

/// When something was, with its date unless that is the day of `now`. The host of a terminal tells
/// no zone, so the text names the one it is in.
fn clockText(ms: Int, now: Int) -> String {
    let day = idiv(ms, 86400000);
    let seconds = idiv(irem(ms, 86400000), 1000);
    let time = join_with(
        [two(idiv(seconds, 3600)), two(irem(idiv(seconds, 60), 60)), two(irem(seconds, 60))],
        ":",
    ) + " UTC";
    if day == idiv(now, 86400000) { time } else { dateText(day) + " " + time }
}

examples clockText {
    case(1798000000000, 1798000060000) => "04:26:40 UTC";
    case(1798000000000, 1798100000000) => "2026-12-23 04:26:40 UTC";
}

/// What a time says at the moment of the drawing. Without its first time it says nothing.
fn timeText(n: ui::Instance, v: View) -> String {
    let since = default(n.since, 0);
    let asOf = default(n.asOf, 0);
    if present(n.at) { clockText(default(n.at, 0), v.now) }
    else if !present(n.since) { "" }
    else if present(n.until) { spanText(max([0, default(n.until, 0) - since]), false) }
    else {
        let now = if present(n.asOf) { asOf + v.now - default(v.heard[str(asOf)], v.now) }
            else { v.now };
        spanText(max([0, now - since]), true)
    }
}

/// The times of the answers from which the ages that run count.
fn answers(n: ui::Instance) -> List<String> {
    let own = if present(n.asOf) && !present(n.until) { [str(default(n.asOf, 0))] } else { [] };
    flatten([own, flatten(map(n.children, |c| answers(c)))])
}

/// `Name: blocks text`.
fn meterRows(n: ui::Instance, room: Int) -> List<Line> {
    let least = number(n.min, 0);
    let most = number(n.max, 1);
    let share = if most > least { (number(n.value, least) - least) / (most - least) } else { 0 };
    let label = oneLine(n.name) + ": ";
    hung(
        [span(label, Look.Plain)],
        row(
            [
                [line([span(blocks(share, min([10, within(width(label), room)])), lookOf(n))])],
                map(fill(content(n, lookOf(n)), within(width(label), room)), |r| line(r)),
            ],
            within(width(label), room),
        ),
        room,
    )
}

/// The bars of a list, each as a share of the largest one, between their texts and their values.
fn barRows(n: ui::Instance, room: Int) -> List<Line> {
    let labels = map(n.children, |c| content(c, Look.Plain));
    let values = map(n.children, |c| default(c.value, ""));
    let most = max(append(map(n.children, |c| number(c.value, 0)), 0));
    let widest = max(append(map(labels, |l| cellsOf(l)), 0));
    let valueCells = max(append(map(values, |t| width(t)), 0));
    let labelCells = if widest + valueCells < room { widest } else { idiv(room, 2) };
    let cells = min([20, room - labelCells - valueCells - 2]);
    flatten(
        map(
            range(len(n.children)),
            |i| {
                let share = if most > 0 { number(n.children[i].value, 0) / most } else { 0 };
                let label = map(fill(labels[i], max([2, labelCells])), |r| line(r));
                let bar = if cells < 4 { [] }
                    else { [span(blocks(share, cells) + " ", lookOf(n.children[i]))] };
                beside(label, labelCells + 1, [line(append(bar, span(values[i], Look.Plain)))])
            },
        ),
    )
}

/// The cells of each column: what its widest text needs. When that is too much, the wide columns
/// share the rest in whole cells, the first ones getting the remainder.
fn shares(needs: List<Int>, room: Int) -> List<Int> {
    if sum(needs) <= room { needs }
    else {
        let level = max(
            append(
                filter(
                    range(1, room + 1),
                    |l| sum(map(needs, |n| min([n, l]))) <= room,
                ),
                0,
            ),
        );
        let rest = room - sum(map(needs, |n| min([n, level])));
        map(
            range(len(needs)),
            |i| {
                let before = count(range(i), |j| needs[j] > level);
                if needs[i] <= level { needs[i] } else { level + (if before < rest { 1 } else { 0 }) }
            },
        )
    }
}

fn longestWord(n: ui::Instance) -> Int {
    max(append(map(split(oneLine(plain(n)), " "), |w| width(w)), 0))
}

/// A table in columns two cells apart. A figure ends at the end of its column, and so does the
/// header above it. Where a column would cut a word of up to 12 cells, each row stands as
/// `Header: cell` below the other.
fn tableRows(n: ui::Instance, room: Int) -> List<Line> {
    let captions = filter(n.children, |c| c.kind == ui::InstanceKind.Caption);
    let table = filter(n.children, |c| c.kind == ui::InstanceKind.TableRow);
    let columns = max(append(map(table, |r| len(r.children)), 0));
    let inColumn = map(
        range(columns),
        |i| map(filter(table, |r| i < len(r.children)), |r| r.children[i]),
    );
    let needs = map(
        inColumn,
        |all| max(append(map(all, |c| cellsOf(content(c, lookOf(c)))), 1)),
    );
    let cells = shares(needs, room - 2 * (columns - 1));
    let words = map(inColumn, |all| max(append(map(all, |c| longestWord(c)), 1)));
    let narrow = any(range(columns), |i| cells[i] < min([12, words[i]]));
    let atEnd = map(inColumn, |all| any(all, |c| c.figure));
    let above = flatten(
        map(captions, |c| map(fill(content(c, Look.Strong), room), |r| line(r))),
    );
    flatten([
        above,
        if narrow { stacked(table, room) }
        else { flatten(map(table, |r| tableRow(r.children, cells, atEnd))) },
    ])
}

fn tableRow(cells: List<ui::Instance>, sizes: List<Int>, atEnd: List<Bool>) -> List<Line> {
    let none: List<Line> = [];
    fold(
        range(len(cells)),
        none,
        |left, i| beside(
            left,
            sum(slice(sizes, 0, i)) + 2 * i,
            map(
                fill(content(cells[i], lookOf(cells[i])), sizes[i]),
                |r| line(
                    if atEnd[i] && (cells[i].figure || cells[i].kind == ui::InstanceKind.HeaderCell) {
                        pushAll(upTo([], sizes[i] - cellsOf(r)), r)
                    } else {
                        r
                    },
                ),
            ),
        ),
    )
}

fn heads(r: ui::Instance) -> Bool {
    all(r.children, |c| c.kind == ui::InstanceKind.HeaderCell)
}

fn stacked(table: List<ui::Instance>, room: Int) -> List<Line> {
    let head = if len(table) > 0 && heads(table[0]) { table[0].children } else { [] };
    let entries = filter(table, |r| !heads(r));
    flatten(
        map(
            range(len(entries)),
            |k| flatten([
                if k > 0 { [line([])] } else { [] },
                flatten(
                    map(
                        range(len(entries[k].children)),
                        |i| {
                            let cell = entries[k].children[i];
                            let label = if i < len(head) { plain(head[i]) + ": " } else { "" };
                            let text = fill(content(cell, lookOf(cell)), within(width(label), room));
                            hung([span(label, Look.Strong)], map(text, |r| line(r)), room)
                        },
                    ),
                ),
            ]),
        ),
    )
}
