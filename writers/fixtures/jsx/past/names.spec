spec 0.1

# A page of texts with names in them (records/console-design.md D237): one that
# is known when the page is built, and the name of each page of the service's
# answer. No screen file has a word for the form of these runs, so this unit is
# written by hand.

package past

use ui::{Binding, Body, Component, Element, MessageText, Page, Query, Repeat, Run, TextRuns}

namesPage : Page {
    file = "names.html"
    title = "Names"
    language = "en"
    entry = names
    mode = System
}

names : Component {
    symbol = "Names"
    body = names_all
}

names_all : Body {
    form = Element
    element = names_column
}

names_column : Element {
    id = "names"
    kind = Column
    children = [names_known, names_live]
}

names_known : Body {
    form = Element
    element = names_known_text
}

names_known_text : Element {
    id = "known"
    kind = Text
    text = names_known_runs
}

names_known_runs : TextRuns {
    runs = [names_known_run]
}

names_known_run : Run {
    form = Binding
    binding = names_known_binding
    inline = Names
}

names_known_binding : Binding {
    expression = "\"Run `spec fmt` before `spec check`, not <b>after</b>.\""
}

names_live : Body {
    form = Query
    query = names_query
}

names_query : Query {
    source = visitPast
    as = "visits"
    body = names_list
    messages = [names_http, names_httpText, names_httpEmpty, names_network, names_answer, names_input]
}

names_list : Body {
    form = Element
    element = names_pages
}

names_pages : Element {
    id = "pages"
    kind = UnorderedList
    children = [names_each]
}

names_each : Body {
    form = Repeat
    repeat = names_repeat
}

names_repeat : Repeat {
    collection = names_collection
    item = "page"
    keyBy = Index
    body = names_item
}

names_collection : Binding {
    expression = "visits.data.pages"
}

names_item : Body {
    form = Element
    element = names_page
}

names_page : Element {
    id = "page"
    kind = ListItem
    text = names_page_runs
}

names_page_runs : TextRuns {
    runs = [names_page_name, names_page_middle, names_page_visits]
}

names_page_name : Run {
    form = Binding
    binding = names_page_name_binding
    inline = Names
}

names_page_name_binding : Binding {
    expression = "page.name"
}

names_page_middle : Run {
    form = Literal
    literal = ": "
}

names_page_visits : Run {
    form = Binding
    binding = names_page_visits_binding
}

names_page_visits_binding : Binding {
    expression = "page.visits"
}

names_unread : TextRuns {
    runs = [names_unread_run]
}

names_unread_run : Run {
    form = Literal
    literal = "The pages cannot be read now."
}

names_http : MessageText {
    code = "http"
    text = names_unread
}

names_httpText : MessageText {
    code = "httpText"
    text = names_unread
}

names_httpEmpty : MessageText {
    code = "httpEmpty"
    text = names_unread
}

names_network : MessageText {
    code = "network"
    text = names_unread
}

names_answer : MessageText {
    code = "answer"
    text = names_unread
}

names_input : MessageText {
    code = "input"
    text = names_unread
}
