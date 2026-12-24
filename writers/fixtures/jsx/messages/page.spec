spec 0.1

# The page of the synthetic screen Messages.jsx, which the reader writes as
# the component `messages` (records/console-design.md D83) of the package
# `messages`, the one it is read into and this page declares (D73). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package messages

use ui::{Argument, Page}

messagesPage : Page {
    file = "messages.html"
    title = "Meldungen"
    language = "de"
    entry = messages
    arguments = [messagesPage_title]
}

messagesPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Meldungen"
}
