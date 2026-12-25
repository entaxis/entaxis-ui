spec 0.1

# What an element of kind Stage shows: a drawing that a script of the project
# makes in a worker of a frame of its own, the value it gets, what it shows in
# words, the words of the button that ends it, and the entries of the page it
# may take a reader to.

package ui

type Drawing {
    script : Resource
    value : Option<Binding>
    about : TextRuns
    stop : TextRuns
    entries : Option<Binding>
    within : Option<TextRuns>

    # Open: the entries and the element that repeats them come together. Needs
    # `present` evaluated at check time.
    check present(entries) == present(within)
}
