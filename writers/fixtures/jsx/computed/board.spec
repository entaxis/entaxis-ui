systems 2

/// The notes on a board, read from a file of data.
package board;

struct Note { word: String }

/// The entries of notes.yaml.
fn notes() -> List<Note>;

struct BoardView { name: String, notes: List<Note> }

fn board_view(found: List<Note>) -> BoardView {
    let r: BoardView = {name: "Harbour", notes: found};
    r
}

system Board {
    let view: BoardView = board_view(notes());
}

instance harbour { system: Board; }
