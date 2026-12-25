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

# `arguments` bind the entry's parameters when the page is built. A
# parameter of a plain value (Text, Natural, Bool) takes a literal text or
# a binding of a constant (`50`, `true`); a Text parameter with a default
# takes it when no argument names it (D80). A parameter of a record type of
# the model takes the one instance an argument of form Record names, and a
# parameter of type `List<T>` every instance of the record type `T`, in the
# model's order, from an argument of form Instances: the page then reads
# what the model stores for them, a field, a field through a reference and
# the number of items of a list (records/page-values-design.md §2.2, D170).
# A parameter of type `System` or `Level`, or of a list of one of them, takes
# what the model declares of the systems an argument of form Declared names
# (facts.spec, D235).
# An entry parameter of type `Service` takes the service view of the model
# and no argument (records/console-design.md §2.1, D47), and one of type
# `Model` the model the page is built from and no argument (D171).
# `bases` send the requests of a use to a run in the page in place of the
# page's origin, one base per use (records/run-host-design.md §8): where a
# screen's service lives is the page's binding, as routes are a build's.
type Page {
    file : Text
    title : Text
    # The primary language of this page, when known (D175).
    language : Option<Text>
    entry : Component
    arguments : List<Argument> = []
    theme : Theme = nightTheme
    mode : ThemeMode = Dark
    unknownText : Text = "unknown"
    bases : List<ApiBase> = []

    check trim(title) != ""
    # RFC 5646 §2.1, the language, optional script and optional region.
    check matches(language, "[A-Za-z]{2,3}") or matches(language, "[A-Za-z]{2,3}-[A-Za-z]{4}") or matches(language, "[A-Za-z]{2,3}-[A-Za-z]{2}") or matches(language, "[A-Za-z]{2,3}-[0-9]{3}") or matches(language, "[A-Za-z]{2,3}-[A-Za-z]{4}-[A-Za-z]{2}") or matches(language, "[A-Za-z]{2,3}-[A-Za-z]{4}-[0-9]{3}")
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
    # One argument per parameter of the entry other than a Service and a
    # Model, which take none (D171), or none for a Text parameter with its
    # default (records/console-design.md D80), each naming a parameter.
    check all a in arguments : contains(entry.parameters.name, a.parameter)
    check all p in entry.parameters : (p.valueType != "ui::Service" and p.valueType != "ui::Model") implies (count(arguments.parameter, p.name) == 1 or (p.default != "" and count(arguments.parameter, p.name) == 0))
    check all p in entry.parameters : (p.valueType == "ui::Service" or p.valueType == "ui::Model") implies not contains(arguments.parameter, p.name)
    # Open: each argument is of its parameter's type. Needs paths through
    # `Option` (Argument.value) and the type of a host expression.
    check entryArguments(entry, arguments)
}

# The model a page is built from, as the page's entry reads it
# (records/page-values-design.md §4.1, §5.4; records/console-design.md
# D171). An entry's parameter of this type takes no argument, as one of
# type `Service` takes none. Its `digest` is the digest of the model in the
# writer's request (spec-plugin/3 `WriterRequest.digest`, `Model::digest`):
# `sha256:` and the 64 hexadecimal digits of the SHA-256 of the model's
# semantic part, of which sources and spans are no part. A page shows it so
# that a reader can tell which model the page was built from: another value
# of a record is another digest, another layout of the source is not. No
# unit declares an instance of it: the writer gives the value.
type Model {
    digest : Text

    check matches(digest, "sha256:[0-9a-f]{64}")
}
