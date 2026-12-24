spec 0.1

# The pages of the synthetic screens of the run host, which the reader writes
# as components of the package `run` (records/run-host-design.md §9.2): Echo.jsx
# (B1), Mirror.jsx (B2, an interpreted program), Actors.jsx (B3, two actors of
# one run), Pair.jsx (B4, two runs) and Narrow.jsx (a refused start). Their bases send the requests of a use to the
# listener `api` of a program run in place of the page's origin (§8). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package run

use ui::{ApiBase, Argument, Page}

echoPage : Page {
    file = "echo.html"
    title = "Echo"
    language = "en"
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

actorsPage : Page {
    file = "actors.html"
    title = "Actors"
    language = "en"
    entry = actors
    bases = [itemsHere, addHere]
}

pairPage : Page {
    file = "pair.html"
    title = "Pair"
    language = "en"
    entry = pair
    bases = [itemsHere, addHere, otherItemsThere]
}

otherItemsThere : ApiBase {
    use = otherItems
    run = otherRun
    listener = "api"
}

narrowPage : Page {
    file = "narrow.html"
    title = "Narrow"
    language = "en"
    entry = narrow
}

mirrorPage : Page {
    file = "mirror.html"
    title = "Mirror"
    language = "en"
    entry = mirror
    bases = [itemsAtMirror, addAtMirror]
}

itemsAtMirror : ApiBase {
    use = items
    run = mirrorRun
    listener = "api"
}

addAtMirror : ApiBase {
    use = add
    run = mirrorRun
    listener = "api"
}
