spec 0.1

# The pages of the synthetic live graph screens Live.jsx and Current.jsx,
# which the reader writes as the components `live` and `current` of the
# package `livegraph`, the one they are read into and these pages declare
# (records/console-design.md D73). Current.jsx leaves the enabled and the
# taken marks out of its call, as entaxis-studio's simulator does (D166). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package livegraph

use ui::{Argument, Page}

livePage : Page {
    file = "live.html"
    title = "Live machine"
    entry = live
    arguments = [livePage_title]
}

livePage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Live machine"
}

currentPage : Page {
    file = "current.html"
    title = "Current state"
    entry = current
    arguments = [currentPage_title]
}

currentPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Current state"
}
