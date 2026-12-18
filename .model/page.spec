spec 0.1

# A published page (0.6.x entaxis-ui-publication Document and the files of
# its producers): the file a writer emits, its title, the entry component it
# projects with the values of the entry's arguments, the theme of its
# appearance and the mode of that theme it shows (records/console-design.md
# D86): by default the kit's `night` theme in its dark mode, whatever the
# reader's system prefers; its light mode only where the page sets `mode =
# Light`, and the one the system prefers where it sets `mode = System`
# (D114).
# `unknownText` is what the page shows for a value its spec-model/2 answer
# gives as unknown (JSON `null`, records/console-design.md D144).

package ui

# `arguments` bind the entry's parameters of plain values (Text, Natural,
# Bool) when the page is built: each names a parameter and gives a literal
# text or a binding of a constant (`50`, `true`); a Text parameter with a
# default takes it when no argument names it (D80). An entry parameter of type
# `Service` takes the service view of the model and no argument
# (records/console-design.md §2.1, D47).
# `bases` send the requests of a use to a run in the page in place of the
# page's origin, one base per use (records/run-host-design.md §8): where a
# screen's service lives is the page's binding, as routes are a build's.
type Page {
    file : Text
    title : Text
    entry : Component
    arguments : List<Argument> = []
    theme : Theme = nightTheme
    mode : ThemeMode = Dark
    unknownText : Text = "unknown"
    bases : List<ApiBase> = []

    check trim(title) != ""
    check trim(unknownText) != ""
    check unique(arguments)
    check unique(bases)
    check unique(bases.use)
    # A document of the site, in its root directory (`index.html`) or below
    # it (`guide/start.html`, records/console-design.md D58).
    check endsWith(file, ".html")
    # The file is page-safe segments joined by `/`, the last a document
    # name, ^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html$, written without
    # groups.
    check matches(file, "[a-zA-Z0-9_/-]+[.]html") and not startsWith(file, "/") and not contains(file, "//") and not contains(file, "/.")
    # One argument per parameter of the entry other than a Service, which
    # takes none, or none for a Text parameter with its default
    # (records/console-design.md D80), each naming a parameter.
    check all a in arguments : contains(entry.parameters.name, a.parameter)
    check all p in entry.parameters : p.valueType != "ui::Service" implies (count(arguments.parameter, p.name) == 1 or (p.default != "" and count(arguments.parameter, p.name) == 0))
    check all p in entry.parameters : p.valueType == "ui::Service" implies not contains(arguments.parameter, p.name)
    # Open: each argument is of its parameter's type. Needs paths through
    # `Option` (Argument.value) and the type of a host expression.
    check entryArguments(entry, arguments)
}
