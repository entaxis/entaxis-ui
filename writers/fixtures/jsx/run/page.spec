spec 0.1

# The page of the synthetic screen Echo.jsx, which the reader writes as the
# component `echo` of the package `run` (records/run-host-design.md §9.2). Its
# bases send the requests of the uses `items` and `add` to the listener `api`
# of the program run `echoRun` in place of the page's origin (§8). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package run

use ui::{ApiBase, Argument, Page}

echoPage : Page {
    file = "echo.html"
    title = "Echo"
    entry = echo
    arguments = [echoPage_title]
    bases = [itemsHere, addHere]
}

echoPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Echo"
}

itemsHere : ApiBase {
    use = items
    run = echoRun
    listener = "api"
}

addHere : ApiBase {
    use = add
    run = echoRun
    listener = "api"
}
