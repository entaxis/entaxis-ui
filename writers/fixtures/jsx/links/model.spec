spec 0.1

# The model the synthetic screen Links.jsx reads its records from
# (records/page-values-design.md §5.1; records/console-design.md D172): two
# issues, whose stored `id` and `title` the screen shows in a table, the
# `title` as the text of a link to an external address. No stored value is
# a part of that address: the writer refuses a screen that puts one there.
# Hand-written spec 0.1, as a fixture's transport is; the reader resolves
# the screen's names against it (`--with`, records/console-design.md D62).

package tracker

type Issue {
    id : Text
    title : Text

    check id != ""
    # Open: the id identifies an issue among the issues of a list. Needs a
    # rule over each list that holds the records.
    check identity(id)
}

collections : Issue {
    id = "collections"
    title = "Collections in a type"
}

loops : Issue {
    id = "loops"
    title = "Loops over a list"
}
