spec 0.1

# The page of the synthetic screen Tally.jsx, which the reader writes as the
# component `tally` of the package `tally`; it takes every part of the model
# beside it and links to itself.

package tally

use ui::{Argument, Page}

tallyPage : Page {
    file = "tally.html"
    title = "Tally"
    language = "en"
    entry = tally
    arguments = [tallyPage_parts]
}

tallyPage_parts : Argument {
    parameter = "parts"
    form = Instances
}
