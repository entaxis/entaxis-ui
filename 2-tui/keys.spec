systems 2

/// The bytes of a keyboard as keys.
package entaxis-ui-terminal;

/// One key. `name` is `text` for characters that were typed and `paste` for a text that was put in
/// as one, both in `text`. Another key has its name: `tab`, `enter`, `up`, `escape`, `ctrl-r`. A
/// `stroke` of the model names a key the same way, a printable character as itself.
struct Key {
    name: String;
    text: String;
}

/// The bytes read so far: the keys in them, and the bytes of a key or of a paste that go on.
struct Scan {
    keys: List<Key>;
    open: List<Int>;
    pasting: Bool;
}

fn key(name: String) -> Key {
    Key {name: name, text: ""}
}

/// The keys of more bytes after what an earlier read left open.
fn scan(before: Scan, bytes: List<Int>) -> Scan {
    fold(bytes, before, |s, b| read(s, b))
}

fn read(s: Scan, b: Int) -> Scan {
    let seq = append(s.open, b);
    let n = len(seq);
    if s.pasting {
        if b == 126 && slice(seq, max([0, n - 6]), n) == [27, 91, 50, 48, 49, 126] {
            let text = Key {name: "paste", text: textOf(slice(seq, 0, n - 6))};
            Scan {keys: append(s.keys, text), open: [], pasting: false}
        } else {
            Scan {keys: s.keys, open: seq, pasting: true}
        }
    } else if cuts(s.open, b) {
        let left = if s.open == [27] { append(s.keys, key("escape")) } else { s.keys };
        take(Scan {keys: left, open: [], pasting: false}, [b])
    } else {
        take(s, seq)
    }
}

/// Whether a byte cannot go on what is open: a second Escape, a control character within a
/// sequence, or no continuation within a character.
fn cuts(open: List<Int>, b: Int) -> Bool {
    len(open) > 0
        && (if open[0] == 27 { b == 27 || len(open) > 1 && b < 32 } else { b < 128 || b > 191 })
}

fn take(s: Scan, seq: List<Int>) -> Scan {
    let found = keyOf(seq);
    if found == null {
        Scan {keys: s.keys, open: seq, pasting: false}
    } else if found.name == "paste" {
        Scan {keys: s.keys, open: [], pasting: true}
    } else if found.name == "" {
        Scan {keys: s.keys, open: [], pasting: false}
    } else if found.name == "text" && len(s.keys) > 0 && s.keys[len(s.keys) - 1].name == "text" {
        let text = s.keys[len(s.keys) - 1].text + found.text;
        let earlier = slice(s.keys, 0, len(s.keys) - 1);
        Scan {
            keys: append(earlier, Key {name: "text", text: text}),
            open: [],
            pasting: false,
        }
    } else {
        Scan {keys: append(s.keys, found), open: [], pasting: false}
    }
}

/// What the bytes left open are once no more follow: a lone Escape is a key, and a sequence that
/// was cut is none. A paste and a character go on.
fn settled(s: Scan) -> Scan {
    if s.pasting || len(s.open) == 0 || s.open[0] != 27 { s }
    else if s.open == [27] {
        Scan {keys: append(s.keys, key("escape")), open: [], pasting: false}
    } else {
        Scan {keys: s.keys, open: [], pasting: false}
    }
}

/// The text of bytes, none when they are no UTF-8.
fn textOf(bytes: List<Int>) -> String {
    let data = bytes_octets(bytes);
    if utf8_valid(data) { octets_text(data, "utf8") } else { "" }
}

/// The key of a whole sequence, absent while bytes are missing. A sequence without a key here has
/// the name "".
fn keyOf(seq: List<Int>) -> Key? {
    let b = seq[0];
    let n = len(seq);
    let size = if b >= 240 { 4 } else if b >= 224 { 3 } else { 2 };
    if b == 27 {
        if n == 1 { null }
        else if seq[1] == 91 || seq[1] == 79 {
            if n == 2 || seq[2] == 91 && n < 4 || seq[n - 1] < 64 { null }
            else { key(sequence(textOf(slice(seq, 2, n)))) }
        }
        else { key(if seq[1] > 32 && seq[1] < 127 { "alt-" + textOf([seq[1]]) } else { "" }) }
    }
    else if b < 32 || b == 127 { key(controlKey(b)) }
    else if b < 128 { Key {name: "text", text: textOf(seq)} }
    else if b < 194 || b > 244 { key("") }
    else if n < size { null }
    else {
        let text = textOf(seq);
        Key {name: if text == "" { "" } else { "text" }, text: text}
    }
}

fn controlKey(b: Int) -> String {
    if b == 9 { "tab" }
    else if b == 13 { "enter" }
    else if b == 8 || b == 127 { "backspace" }
    else if b == 0 { "ctrl-space" }
    else if b <= 26 { "ctrl-" + textOf([b + 96]) }
    else { "" }
}

/// The name of a sequence after `ESC [` or `ESC O`: a letter or a number with `~`, and between
/// them the modifier as xterm counts it.
fn sequence(code: String) -> String {
    let parts = split(regex_replace(code, "[A-Za-z~]$", ""), ";");
    let last = slice(code, len(code) - 1, len(code));
    let letters: Map<String, String> = {
        A: "up",
        B: "down",
        C: "right",
        D: "left",
        H: "home",
        F: "end",
        Z: "backtab",
    };
    let numbers: Map<String, String> = {
        "1": "home",
        "3": "delete",
        "4": "end",
        "5": "pageup",
        "6": "pagedown",
        "7": "home",
        "8": "end",
        "200": "paste",
    };
    let modifiers: Map<String, String> = {"2": "shift-", "3": "alt-", "5": "ctrl-"};
    let name = default(if last == "~" { numbers[parts[0]] } else { letters[last] }, "");
    let modifier = if len(parts) < 2 || parts[1] == "1" { "" }
        else { default(modifiers[parts[1]], "?") };
    if name == "" || modifier == "?" { "" } else { modifier + name }
}
