spec 0.1

# The page of the synthetic screen Figures.jsx, which the reader writes as
# the component `figures` (records/console-design.md D100) of the package
# `figures`, the one it is read into and this page declares (D73). It gives
# no argument, so the entry's parameter `period` takes its default. As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package figures

use ui::{Page}

figuresPage : Page {
    file = "figures.html"
    title = "Figures"
    language = "en"
    entry = figures
}
