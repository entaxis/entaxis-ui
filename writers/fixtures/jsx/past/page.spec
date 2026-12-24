spec 0.1

# The page of the synthetic screen Past.jsx, which the reader writes as the
# component `past` of the package `past`; it takes the report of the model
# beside it, and shows the mode its reader prefers (D86), so a browser test
# sees the line in both.

package past

use ui::{Argument, Page}

pastPage : Page {
    file = "past.html"
    title = "Past"
    language = "en"
    entry = past
    mode = System
    arguments = [pastPage_report]
}

pastPage_report : Argument {
    parameter = "report"
    form = Record
    record = "shop::report"
}
