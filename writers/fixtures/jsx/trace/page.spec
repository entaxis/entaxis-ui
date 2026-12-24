spec 0.1

# The page of the synthetic trace screen Trace.jsx, which the reader writes
# as the component `trace` (records/console-design.md D50) of the package
# `trace`, the one it is read into and this page declares (D73). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package trace

use ui::{Argument, Binding, Page}

tracePage : Page {
    file = "trace.html"
    title = "Session trace"
    language = "en"
    entry = trace
    arguments = [tracePage_title, tracePage_limit]
}

tracePage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Session trace"
}

tracePage_limit : Argument {
    parameter = "limit"
    form = Binding
    value = tracePage_limit_v
}

tracePage_limit_v : Binding {
    expression = "50"
}
