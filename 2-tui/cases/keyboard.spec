systems 2

/// What the bytes of a keyboard are read as.
package entaxis-ui-terminal-cases;
use entaxis-ui-terminal;

/// The names of keys, a typed or pasted text as it is.
fn names(keys: List<Key>) -> List<String> {
    map(keys, |k| if k.text == "" { k.name } else { k.name + ":" + k.text })
}

system Keyboard {
    state { scan: Scan = {keys: [], open: [], pasting: false}; }

    operation send(data: String) {
        update { scan: scan(Scan {keys: [], open: state.scan.open, pasting: state.scan.pasting}, octets_bytes(data)) };
    }

    operation settle() { update { scan: settled(state.scan) }; }

    scenario typed-text {
        step send(data: octets("Is it 7?", "utf8"));
        step expect { names(state.scan.keys) == ["text:Is it 7?"]; };
        // A character of three bytes in three pieces.
        step send(data: bytes_octets([231]));
        step expect { names(state.scan.keys) == []; };
        step send(data: bytes_octets([183]));
        step expect { names(state.scan.keys) == []; };
        step send(data: bytes_octets([145, 33]));
        step expect { names(state.scan.keys) == ["text:緑!"]; };
        step send(data: octets("a\r\tb\u{7f}", "utf8"));
        step expect { names(state.scan.keys) == ["text:a", "enter", "tab", "text:b", "backspace"]; };
    }

    scenario named-keys {
        step send(data: octets("\u{1b}[A\u{1b}[B\u{1b}[C\u{1b}[D\u{1b}[H\u{1b}[F", "utf8"));
        step expect { names(state.scan.keys) == ["up", "down", "right", "left", "home", "end"]; };
        // The same keys while the terminal is in its application mode.
        step send(data: octets("\u{1b}OA\u{1b}OB\u{1b}OH\u{1b}OF", "utf8"));
        step expect { names(state.scan.keys) == ["up", "down", "home", "end"]; };
        step send(data: octets("\u{1b}[5~\u{1b}[6~\u{1b}[3~\u{1b}[1~\u{1b}[4~\u{1b}[Z", "utf8"));
        step expect {
            names(state.scan.keys) == ["pageup", "pagedown", "delete", "home", "end", "backtab"];
        };
        step send(data: octets("\u{1b}[1;2A\u{1b}[1;5C\u{1b}[1;3B", "utf8"));
        step expect { names(state.scan.keys) == ["shift-up", "ctrl-right", "alt-down"]; };
        step send(data: octets("\u{1}\u{3}\n\u{1b}x", "utf8"));
        step expect { names(state.scan.keys) == ["ctrl-a", "ctrl-c", "ctrl-j", "alt-x"]; };
        // A sequence without a name here is no text either.
        step send(data: octets("\u{1b}[?25hq", "utf8"));
        step expect { names(state.scan.keys) == ["text:q"]; };
    }

    scenario an-escape-alone-and-a-cut-sequence {
        step send(data: octets("\u{1b}", "utf8"));
        step expect { names(state.scan.keys) == []; };
        step send(data: octets("[", "utf8"));
        step expect { names(state.scan.keys) == []; };
        step send(data: octets("6~", "utf8"));
        step expect { names(state.scan.keys) == ["pagedown"]; };
        step send(data: octets("\u{1b}", "utf8"));
        step settle();
        step expect { names(state.scan.keys) == ["escape"]; state.scan.open == []; };
        step send(data: octets("\u{1b}[1;", "utf8"));
        step settle();
        step expect { names(state.scan.keys) == []; state.scan.open == []; };
    }

    scenario a-paste-is-one-key {
        step send(data: octets("a\u{1b}[200~one\ttwo\r\nthree \u{1b}[A\u{1b}[201~b", "utf8"));
        step expect {
            names(state.scan.keys) == ["text:a", "paste:one\ttwo\r\nthree \u{1b}[A", "text:b"];
        };
        step send(data: octets("\u{1b}[200~one\r", "utf8"));
        step expect { names(state.scan.keys) == []; state.scan.pasting; };
        step send(data: octets("two\u{1b}[20", "utf8"));
        step expect { names(state.scan.keys) == []; };
        step send(data: octets("1~\r", "utf8"));
        step expect { names(state.scan.keys) == ["paste:one\rtwo", "enter"]; !state.scan.pasting; };
    }
}
