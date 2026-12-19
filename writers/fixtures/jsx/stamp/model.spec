spec 0.1

# The model the synthetic screen Stamp.jsx is built from
# (records/page-values-design.md §4.1, §5.4; records/console-design.md
# D171): one note, whose title the page shows beside the digest of the
# model. The tests change the title, which changes the digest, and write
# this text anew with other spaces, lines and comments, which does not.
# Hand-written spec 0.1, as a fixture's transport is.

package notes

type Note {
    title : Text

    check title != ""
}

first : Note {
    title = "First note"
}
