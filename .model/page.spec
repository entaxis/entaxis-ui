spec 0.1

# A published page (0.6.x entaxis-ui-publication Document and the files of
# its producers): the file a writer emits, its title, the entry component it
# projects with the values of the entry's arguments, and the theme of its
# appearance.

package ui

# `arguments` bind the entry's parameters of plain values (Text, Natural,
# Bool) when the page is built: each names a parameter and gives a literal
# text or a binding of a constant (`50`, `true`). An entry parameter of type
# `Service` takes the service view of the model and no argument
# (records/console-design.md §2.1, D47).
type Page {
    file : Text
    title : Text
    entry : Component
    arguments : List<Argument> = []
    theme : Theme = kitTheme

    check trim(title) != ""
    check unique(arguments)
    # A document of the site, in its root directory (`index.html`) or below
    # it (`guide/start.html`, records/console-design.md D58).
    check endsWith(file, ".html")
    # Open: the file is page-safe segments joined by `/`, the last a
    # document name, ^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html$. Needs a
    # built-in that matches a text pattern.
    check pageFile(file)
    # Open: one argument per parameter of the entry other than a Service,
    # each naming a parameter and of its type. Needs quantifiers over list
    # items and a projection of their fields.
    check entryArguments(entry, arguments)
}
