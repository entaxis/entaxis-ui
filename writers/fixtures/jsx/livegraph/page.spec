spec 0.1

# The page of the synthetic live graph screen Live.jsx, which the reader
# writes as the component `live` of the package `livegraph`, the one it is
# read into and this page declares (records/console-design.md D73). As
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
