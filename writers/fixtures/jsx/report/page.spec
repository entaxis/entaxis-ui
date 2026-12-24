spec 0.1

# The page of the synthetic report screen Report.jsx, which the reader
# writes as the component `report` (records/console-design.md D105 to D107)
# of the package `report`, the one it is read into and this page declares
# (D73). As console/page.spec, it is library source in spec 0.1: no JSX
# form writes a page.

package report

use ui::{Argument, Page}

reportPage : Page {
    file = "report.html"
    title = "Nightly run"
    language = "en"
    entry = report
    arguments = [reportPage_title]
}

reportPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Nightly run"
}
