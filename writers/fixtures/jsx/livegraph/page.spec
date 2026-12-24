spec 0.1

# The pages of the synthetic live graph screens Live.jsx, Current.jsx and
# Hidden.jsx, which the reader writes as the components `live`, `current`
# and `hidden` of the package `livegraph`, the one they are read into and
# these pages declare (records/console-design.md D73). Current.jsx leaves the
# enabled and the taken marks out of its call, as entaxis-studio's simulator
# does (D166). Hidden.jsx draws the graph in the second panel of segmented
# tabs and in a closed disclosure, hidden when the answer arrives (D167). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package livegraph

use ui::{Argument, Page}

livePage : Page {
    file = "live.html"
    title = "Live machine"
    language = "en"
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
    language = "en"
    entry = current
    arguments = [currentPage_title]
}

currentPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Current state"
}

hiddenPage : Page {
    file = "hidden.html"
    title = "Hidden machine"
    language = "en"
    entry = hidden
    arguments = [hiddenPage_title]
}

hiddenPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Hidden machine"
}
