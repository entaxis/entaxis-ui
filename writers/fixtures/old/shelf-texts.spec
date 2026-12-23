systems 2

package shelf-texts;

/// The text of a value, an empty one of null.
fn sh_text(value: Any) -> String { if value == null { "" } else { str(value) } }

/// The part of an address that the title of a book gives.
fn sh_slug(title: Any) -> String { replace(lower(str(title)), " ", "-") }

/// Whether a book is out for more than three weeks.
fn sh_late(book: Any) -> Bool { default(book.days, 0) > 21 }

/// What a number of the shelf counts.
fn sh_help(label: String) -> String { "Books: " + label }

/// The script of the old page.
fn sh_script() -> String { "" }
