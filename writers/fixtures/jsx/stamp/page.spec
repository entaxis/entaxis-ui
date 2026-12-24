spec 0.1

# The page of the synthetic screen Stamp.jsx, which the reader writes as the
# component `stamp` of the package `stamp`, the one it is read into and this
# page declares (records/console-design.md D73). Its entry's parameter
# `model` of type `ui::Model` takes the model the page is built from and no
# argument (D171); `note` takes one record of that model by its name (D170).
# As console/page.spec, it is library source in spec 0.1: no JSX form writes
# a page.

package stamp

use ui::{Argument, Page}

stampPage : Page {
    file = "stamp.html"
    title = "Stamp"
    language = "en"
    entry = stamp
    arguments = [stampPage_note]
}

stampPage_note : Argument {
    parameter = "note"
    form = Record
    record = "notes::first"
}
