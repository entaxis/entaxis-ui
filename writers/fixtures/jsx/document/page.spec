spec 0.1

# The page of the synthetic guide screen Guide.jsx, which the reader writes
# as the component `guide` (records/console-design.md D51). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

use ui::{Page}

guidePage : Page {
    file = "docs/guide.html"
    title = "Shop guide"
    entry = guide
}
