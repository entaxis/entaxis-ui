spec 0.1

# The page of the synthetic screen Tones.jsx, which the reader writes as the
# component `tones` (records/console-design.md D101) of the package `tones`,
# the one it is read into and this page declares (D73). It gives no
# argument, so the entry's parameter `collection` takes its default. As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package tones

use ui::{Page}

tonesPage : Page {
    file = "tones.html"
    title = "States"
    language = "en"
    entry = tones
}
