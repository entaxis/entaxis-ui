spec 0.1

# The page of the synthetic screen Steps.jsx, which the reader writes as the
# component `steps` (records/console-design.md D80) of the package
# `labels`, the one it is read into and this page declares (D73). It gives
# no argument, so the entry's parameter `title` takes its default. As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package labels

use ui::{Page}

labelsPage : Page {
    file = "labels.html"
    title = "Labels"
    language = "en"
    entry = steps
}
