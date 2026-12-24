spec 0.1

# The page of the synthetic screen Front.jsx, which the reader writes as the
# component `front` of the package `site`; it takes every shelf of the model
# beside it.

package site

use ui::{Argument, Page}

frontPage : Page {
    file = "site.html"
    title = "Library"
    language = "en"
    entry = front
    arguments = [frontPage_shelves]
}

frontPage_shelves : Argument {
    parameter = "shelves"
    form = Instances
}
