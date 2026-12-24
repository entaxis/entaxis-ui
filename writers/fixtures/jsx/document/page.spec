spec 0.1

# The page of the synthetic guide screen Guide.jsx, which the reader writes
# as the component `guide` (records/console-design.md D51) of the package
# `document`, the one it is read into and this page declares (D73). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package document

use ui::{Page}

guidePage : Page {
    file = "docs/guide.html"
    title = "Shop guide"
    language = "en"
    entry = guide
}
