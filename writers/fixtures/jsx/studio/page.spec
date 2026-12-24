spec 0.1

# The page of the synthetic studio screen Studio.jsx, which the reader
# writes as the component `studio` (records/console-design.md D67) of the
# package `studio`, the one it is read into and this page declares (D73). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package studio

use ui::{Argument, Page}

studioPage : Page {
    file = "studio.html"
    title = "Studio"
    language = "en"
    entry = studio
    arguments = [studioPage_title]
}

studioPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Studio"
}
