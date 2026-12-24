systems 2

/// The screen: what a key does, which rows show, the bytes a terminal is sent.
package entaxis-ui-terminal;
use ui;

/// How the rows in view move after a key: not at all, so that the focus shows, or by the reader.
enum Move { Stay, Show, Up, Down, PageUp, PageDown, First, Last }

/// What a key does.
struct Change {
    view: View;
    action: ui::ResolvedAction?;
    move: Move;
    /// The typed characters after the one that was taken.
    rest: String;
    /// Whether the key asks the program to end.
    ends: Bool;
}

/// The tree a screen draws: the program's own, or in place of a tree with elements that have no
/// form in cells the name of each of them, so that none is left out without a word.
fn shownOf(tree: ui::Instance, refused: List<String>) -> ui::Instance {
    if refused == [] { tree }
    else {
        ui::Instance {
            path: tree.path,
            id: tree.id,
            kind: ui::InstanceKind.Column,
            children: map(
                range(len(refused)),
                |i| ui::Instance {
                    path: append(tree.path, "refused-" + str(i)),
                    id: "refused-" + str(i),
                    kind: ui::InstanceKind.Text,
                    text: refused[i],
                },
            ),
        }
    }
}

/// The rows that scroll: those above and below them stay. `holds` is false when the whole screen
/// scrolls.
struct Window {
    above: Int;
    below: Int;
    total: Int;
    room: Int;
    holds: Bool;
}

/// A row as bytes, and the look the terminal is in after it.
struct Drawing {
    text: String;
    look: String;
}

/// The control that has the focus: the one of that address, else the innermost one that held it,
/// else the first of the screen.
fn focused(all: List<Stop>, focus: String) -> Stop? {
    let holders = filter(all, |s| focus == s.address || startswith(focus, s.address + "/"));
    if len(holders) > 0 { holders[len(holders) - 1] }
    else if len(all) > 0 { all[0] }
    else { null }
}

fn at(v: View, focus: String) -> View {
    View {
        focus: focus,
        cursor: if focus == v.focus { v.cursor } else { null },
        drafts: v.drafts,
        open: v.open,
        tabs: v.tabs,
        now: v.now,
        heard: v.heard,
    }
}

fn drafted(v: View, field: String, text: String, cursor: Int?) -> View {
    View {
        focus: v.focus,
        cursor: cursor,
        drafts: put(v.drafts, field, text),
        open: v.open,
        tabs: v.tabs,
        now: v.now,
        heard: v.heard,
    }
}

fn change(v: View, move: Move) -> Change {
    Change {view: v, action: null, move: move, rest: "", ends: false}
}

/// A key on a screen. The focused field takes the keys of its text; Tab, Enter and the page keys
/// have one meaning everywhere; every other key takes the action whose stroke names it, also
/// while a field has the focus.
fn pressing(k: Key, tree: ui::Instance, seen: View) -> Change {
    let all = stops(tree, seen, null);
    let stop = focused(all, seen.focus);
    let v = at(seen, if stop == null { "" } else { stop.address });
    let typing = k.name == "text";
    let name = if typing { slice(k.text, 0, 1) } else { k.name };
    let rest = if typing { slice(k.text, 1, len(k.text)) } else { "" };
    let action = find(offered(tree, v), |a| a.stroke == name);
    let done = if stop != null && typed(stop.node) && edits(k, stop.node) {
        edited(k, stop, v)
    } else if name == "tab" || name == "backtab" {
        change(at(v, beyond(all, v.focus, name == "tab")), Move.Show)
    } else if name == "enter" || name == " " {
        if stop == null { change(v, Move.Stay) } else { taken(stop, all, v) }
    } else if name == "pageup" { change(v, Move.PageUp) }
    else if name == "pagedown" { change(v, Move.PageDown) }
    else if name == "home" { change(v, Move.First) }
    else if name == "end" { change(v, Move.Last) }
    else if action != null { sent(action, all, v) }
    else if name == "up" { change(v, Move.Up) }
    else if name == "down" { change(v, Move.Down) }
    else { change(v, Move.Stay) };
    let whole = stop != null && typed(stop.node);
    Change {
        view: done.view,
        action: done.action,
        move: done.move,
        rest: if whole { "" } else { rest },
        ends: name == "ctrl-c" && action == null,
    }
}

/// The address of the next control, or of the one before.
fn beyond(all: List<Stop>, focus: String, forward: Bool) -> String {
    if len(all) == 0 { "" }
    else {
        let here = index_of(map(all, |s| s.address), focus);
        all[mod(here + (if forward { 1 } else { -1 }), len(all))].address
    }
}

/// The keys a field uses. A line break is one of a field with several lines.
fn edits(k: Key, n: ui::Instance) -> Bool {
    contains(
        ["text", "paste", "backspace", "delete", "left", "right", "home", "end"],
        k.name,
    )
        || k.name == "ctrl-j" && present(n.rows)
}

/// A typed text as a field takes it: without control characters, a line break as a blank in a
/// field of one line.
fn entry(text: String, several: Bool) -> String {
    let lines = regex_replace(regex_replace(text, "\r\n?", "\n"), "\t", " ");
    regex_replace(
        if several { lines } else { regex_replace(lines, "\n+", " ") },
        "[\u{0}-\u{9}\u{b}-\u{1f}\u{7f}-\u{9f}]",
        "",
    )
}

fn edited(k: Key, stop: Stop, v: View) -> Change {
    let several = present(stop.node.rows);
    let draft = draftOf(stop.node, v);
    let size = len(draft);
    let here = min([default(v.cursor, size), size]);
    let before = slice(draft, 0, here);
    let after = slice(draft, here, size);
    let above = split(before, "\n");
    let lineStart = here - len(above[len(above) - 1]);
    let lineEnd = here + len(split(after, "\n")[0]);
    let text = if k.name == "ctrl-j" { "\n" } else { entry(k.text, several) };
    let next = if k.name == "text" || k.name == "paste" || k.name == "ctrl-j" {
        drafted(v, stop.address, before + text + after, here + len(text))
    }
    else if k.name == "backspace" && here > 0 {
        drafted(v, stop.address, slice(before, 0, here - 1) + after, here - 1)
    }
    else if k.name == "delete" && here < size {
        drafted(v, stop.address, before + slice(after, 1, len(after)), here)
    }
    else {
        let cursor = if k.name == "left" { max([0, here - 1]) }
            else if k.name == "right" { min([size, here + 1]) }
            else if k.name == "home" { lineStart }
            else if k.name == "end" { lineEnd }
            else { here };
        View {focus: v.focus, cursor: cursor, drafts: v.drafts, open: v.open, tabs: v.tabs, now: v.now, heard: v.heard}
    };
    change(next, Move.Show)
}

/// Enter or Space on a control: a button's action, the submission of a field's form, or the
/// control's own state.
fn taken(stop: Stop, all: List<Stop>, v: View) -> Change {
    let n = stop.node;
    let action = if typed(n) { stop.submit } else if pressed(n) { actionOf(n, stop.submit) }
        else { null };
    if action != null { sent(action, all, v) }
    else if n.control == ui::Control.Checkbox {
        let next = if draftOf(n, v) == "true" { "false" } else { "true" };
        change(drafted(v, stop.address, next, null), Move.Show)
    }
    else if n.control == ui::Control.Option {
        change(drafted(v, stop.owner, default(n.value, plain(n)), null), Move.Show)
    }
    else if n.control == ui::Control.Tab {
        change(
            View {
                focus: v.focus,
                cursor: null,
                drafts: v.drafts,
                open: v.open,
                tabs: put(v.tabs, stop.owner, stop.address),
                now: v.now,
                heard: v.heard,
            },
            Move.Show,
        )
    }
    else if n.control == ui::Control.Disclosure {
        change(
            View {
                focus: v.focus,
                cursor: null,
                drafts: v.drafts,
                open: put(v.open, stop.address, !default(v.open[stop.address], false)),
                tabs: v.tabs,
                now: v.now,
                heard: v.heard,
            },
            Move.Show,
        )
    }
    else { change(v, Move.Stay) }
}

/// An action that is taken. A form that misses a value it needs sends nothing: the field or the
/// choice gets the focus.
fn sent(action: ui::ResolvedAction, all: List<Stop>, v: View) -> Change {
    let empty = find(
        all,
        |s| action.event == ui::UiEvent.Submit && s.submit == action && s.missing,
    );
    if empty != null { change(at(v, empty.address), Move.Show) }
    else { Change {view: v, action: action, move: Move.Stay, rest: "", ends: false} }
}

/// Where the rows that scroll are. A region with less than three rows of room does not hold: the
/// whole screen scrolls then.
fn windowOf(lines: List<Line>, height: Int) -> Window {
    let moving = filter(range(len(lines)), |i| lines[i].moves);
    let above = if len(moving) > 0 { moving[0] } else { 0 };
    let below = if len(moving) > 0 { len(lines) - 1 - moving[len(moving) - 1] } else { 0 };
    let room = height - above - below;
    if len(moving) > 0 && room >= 3 {
        Window {
            above: above,
            below: below,
            total: len(lines) - above - below,
            room: room,
            holds: true,
        }
    } else {
        Window {above: 0, below: 0, total: len(lines), room: height, holds: false}
    }
}

fn lastTop(w: Window) -> Int {
    max([0, w.total - w.room])
}

/// The rows of the focus and of its parts, counted from the first one that scrolls.
fn focusRows(lines: List<Line>, w: Window, focus: String) -> List<Int> {
    filter(
        range(w.total),
        |i| {
            let l = lines[w.above + i];
            any(l.spans, |s| s.cursor || focus != "" && s.control == focus)
                || focus != "" && (l.part == focus || startswith(l.part, focus + "/"))
        },
    )
}

/// The first row that shows of those that scroll. With `follow` the last one shows, and with
/// `show` the row of the focus does.
fn topOf(
    lines: List<Line>,
    w: Window,
    focus: String,
    top: Int,
    follow: Bool,
    show: Bool,
) -> Int {
    let base = if w.holds && follow { lastTop(w) } else { min([max([0, top]), lastTop(w)]) };
    let found = focusRows(lines, w, focus);
    if !show || len(found) == 0 { base }
    else {
        let first = found[0];
        let last = found[len(found) - 1];
        if first < base { first }
        else if last >= base + w.room { min([first, last - w.room + 1]) }
        else { base }
    }
}

/// The first row after the reader moved the rows.
fn moved(top: Int, w: Window, move: Move) -> Int {
    let page = max([1, w.room - 1]);
    let next = match move {
        Move.Up => top - 1,
        Move.Down => top + 1,
        Move.PageUp => top - page,
        Move.PageDown => top + page,
        Move.First => 0,
        Move.Last => lastTop(w),
        _ => top,
    };
    min([max([0, next]), lastTop(w)])
}

fn scrolls(move: Move) -> Bool {
    move != Move.Stay && move != Move.Show
}

/// The rows of the whole terminal, as many as it has.
fn view(lines: List<Line>, w: Window, top: Int, height: Int) -> List<Line> {
    let inside = slice(lines, w.above, w.above + w.total);
    let part = slice(inside, top, min([w.total, top + w.room]));
    let blank = map(range(w.room - len(part)), |i| line([]));
    let all = flatten([
        slice(lines, 0, w.above),
        part,
        blank,
        slice(lines, w.above + w.total, len(lines)),
    ]);
    slice(all, 0, height)
}

/// The number of a look in the terminal's own colours, `7` for what has the focus.
fn style(s: Span, focus: String) -> String {
    let look = match s.look {
        Look.Plain => "0",
        Look.Strong => "0;1",
        Look.Muted => "0;2",
        Look.Ok => "0;32",
        Look.Info => "0;36",
        Look.Warn => "0;33",
        Look.Error => "0;31",
    };
    if s.cursor || focus != "" && s.control == focus { look + ";7" } else { look }
}

/// A row as the terminal takes it, from the plain look and back to it.
fn lineText(l: Line, focus: String) -> String {
    let start: Drawing = Drawing {text: "", look: "0"};
    let all = fold(
        l.spans,
        start,
        |d, s| {
            let look = style(s, focus);
            Drawing {
                text: d.text + (if look == d.look { "" } else { "\u{1b}[" + look + "m" }) + s.text,
                look: look,
            }
        },
    );
    if all.look == "0" { all.text } else { all.text + "\u{1b}[0m" }
}

/// The bytes that turn one frame into the next: each row that changed, at its place. A frame of
/// another size begins on an empty screen. A row is cleared before it is written, because a
/// terminal that has filled its last column would clear that column after it.
fn bytes(before: List<String>, now: List<String>) -> String {
    let fresh = len(before) != len(now);
    let changed = filter(
        range(len(now)),
        |i| if fresh { now[i] != "" } else { now[i] != before[i] },
    );
    let parts = map(
        changed,
        |i| "\u{1b}[" + str(i + 1) + ";1H" + (if fresh { "" } else { "\u{1b}[2K" }) + now[i],
    );
    (if fresh { "\u{1b}[0m\u{1b}[2J" } else { "" }) + join_with(parts, "")
}

/// The rows of a frame as a person reads them: without their looks, and without the empty rows at
/// its end. A test of a program compares these.
fn readable(frame: List<String>) -> List<String> {
    let all = map(frame, |r| regex_replace(r, "\u{1b}\\[[0-9;]*m", ""));
    slice(all, 0, max(append(map(filter(range(len(all)), |i| all[i] != ""), |i| i + 1), 0)))
}

/// One screen on one terminal. A program extends it: it gives `tree`, which may read the drafts of
/// the state, and takes the events.
///
/// Every key is one step of its own, so the program's answer to one is there before the next one
/// is taken. A frame is drawn when no key waits.
///
/// A tree with an element that has no form in cells breaks the invariant, so a test of the program
/// fails, and the screen shows the names of those elements in its place.
system Screen {
    params {
        /// The one line a terminal below 16 columns or 8 rows shows.
        enlarge: String = "Enlarge window";
        /// The seconds after which an Escape without a second byte is the key itself.
        pause: Number = 0.05;
    }
    state {
        width: Int = 0;
        height: Int = 0;
        focus: String = "";
        cursor: Int? = null;
        drafts: Map<String, String> = {};
        open: Map<String, Bool> = {};
        tabs: Map<String, String> = {};
        /// The time of day the host last said, and when the screen first held each answer an age
        /// counts from (View).
        now: Int = 0;
        heard: Map<String, Int> = {};
        /// The first row that shows of those that scroll, and whether their end stays in view.
        top: Int = 0;
        follow: Bool = false;
        /// Whether the next frame shows the row of the focus.
        show: Bool = false;
        /// The keys that wait, and the bytes of one that goes on.
        keys: List<Key> = [];
        rest: List<Int> = [];
        pasting: Bool = false;
        deadline: Number? = null;
        /// The rows the terminal shows.
        frame: List<String> = [];
    }

    let tree: ui::Instance = ui::Instance {
        path: ["screen"],
        id: "screen",
        kind: ui::InstanceKind.Column,
    };
    let refused = unshown(tree);
    let shown = shownOf(tree, refused);
    let kept = View {
        focus: state.focus,
        cursor: state.cursor,
        drafts: state.drafts,
        open: state.open,
        tabs: state.tabs,
        now: state.now,
        heard: state.heard,
    };
    let stop = focused(stops(shown, kept, null), kept.focus);
    let seen = at(kept, if stop == null { "" } else { stop.address });
    let small = state.width < 16 || state.height < 8;
    let lines = if small {
        [line(pour([span(params.enlarge, Look.Plain)], max([2, state.width]))[0])]
    } else {
        rows(shown, state.width, seen, null)
    };
    let window = windowOf(lines, state.height);
    let top = topOf(lines, window, seen.focus, state.top, state.follow, state.show);
    let next = map(view(lines, window, top, state.height), |l| lineText(l, seen.focus));

    invariant let.refused == [];

    /// A person took an action of the screen.
    event Acted { action: String; arguments: Map<String, Any>; }
    /// The bytes the terminal is sent.
    event Painted { data: String; }
    /// Ctrl-C on a screen without an action of that key: the program ends.
    event Ended {}

    /// The size of the terminal. A focus that was in view stays there.
    operation resize(width: Int, height: Int) {
        require width > 0 && height > 0 else size;
        let there = focusRows(lines, window, seen.focus);
        update {
            width: width,
            height: height,
            frame: [],
            show: len(there) > 0 && there[0] >= top && there[0] < top + window.room,
        };
    }

    /// The time of day, in milliseconds since 1970 in UTC, which the host says once a second. The
    /// ages on the screen count on, and a frame is drawn when one of them reads otherwise.
    operation clock(now: Int) {
        let none: Map<String, Int> = {};
        update {
            now: now,
            heard: fold(answers(shown), none, |all, a| put(all, a, default(state.heard[a], now))),
        };
    }

    /// Bytes of the keyboard, as they came: a key or a character may be cut anywhere.
    operation receive(data: String) {
        let found = scan(
            Scan {keys: state.keys, open: state.rest, pasting: state.pasting},
            octets_bytes(data),
        );
        let waits = !found.pasting && len(found.open) > 0 && found.open[0] == 27;
        update {
            keys: found.keys,
            rest: found.open,
            pasting: found.pasting,
            deadline: if waits { t + params.pause } else { null },
        };
    }

    /// No byte followed an Escape in time.
    #[at(state.deadline)]
    operation idle() {
        let found = settled(Scan {keys: state.keys, open: state.rest, pasting: state.pasting});
        update { keys: found.keys, rest: found.open, deadline: null };
    }

    /// The program writes the draft of a field, as after a message was sent. A program of which a
    /// part gives the text declares this operation again, `#[on(…)]` the event of that part.
    operation write(field: String, text: String) {
        update {
            drafts: put(state.drafts, field, text),
            cursor: if seen.focus == field { null } else { state.cursor },
            show: true,
        };
    }

    #[auto(true)]
    operation press() {
        require len(state.keys) > 0;
        let k = state.keys[0];
        let later = slice(state.keys, 1, len(state.keys));
        // Nobody acts on controls that do not show.
        let c = if small {
            Change {
                view: seen,
                action: null,
                move: Move.Stay,
                rest: "",
                ends: k.name == "ctrl-c",
            }
        } else {
            pressing(k, shown, seen)
        };
        let first = if scrolls(c.move) { moved(top, window, c.move) } else { top };
        emit Acted {
            action: if c.action == null { "" } else { c.action.action },
            arguments: if c.action == null { {} } else { c.action.arguments },
        } when c.action != null;
        emit Ended {} when c.ends;
        update {
            focus: c.view.focus,
            cursor: c.view.cursor,
            drafts: c.view.drafts,
            open: c.view.open,
            tabs: c.view.tabs,
            top: first,
            follow: if scrolls(c.move) { window.holds && first == lastTop(window) }
                else { state.follow },
            show: c.move == Move.Show,
            keys: if c.rest == "" { later }
                else { flatten([[Key {name: "text", text: c.rest}], later]) },
        };
    }

    #[auto(true)]
    operation paint() {
        require state.height > 0 && len(state.keys) == 0;
        require next != state.frame || state.show;
        emit Painted {data: bytes(state.frame, next)} when next != state.frame;
        update {
            frame: next,
            top: top,
            follow: window.holds && top == lastTop(window),
            show: false,
        };
    }
}
