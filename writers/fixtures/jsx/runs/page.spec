spec 0.1

# The page of the synthetic screen Runs.jsx, which the reader writes as the
# component `runs` of the package `runs` (records/console-design.md D188). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package runs

use ui::{Page}

runsPage : Page {
    file = "runs.html"
    title = "Runs"
    language = "en"
    entry = runs
}
