spec 0.1

# The records the synthetic screen Borrowed.jsx shows as rows that open
# (records/console-design.md D186): three loans of a library.

package library

type LoanState = Due | Late | Returned

type Loan {
    id : Text
    title : Text
    reader : Text
    state : LoanState
    note : Text = ""

    check id != ""
    check identity(id)
}

atlas : Loan {
    id = "atlas"
    title = "An atlas of rivers"
    reader = "Lent to the reading room"
    state = Due
    note = "The map of the delta is loose."
}

grammar : Loan {
    id = "grammar"
    title = "A short grammar"
    reader = "Lent to the evening class"
    state = Late
}

songs : Loan {
    id = "songs"
    title = "Songs for two voices"
    reader = "Back on its shelf"
    state = Returned
}
