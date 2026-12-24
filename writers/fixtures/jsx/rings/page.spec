spec 0.1

# The page of the synthetic screen Rings.jsx, which the reader writes as the
# component `rings` of the package `rings`; it takes every part of the model
# beside it.

package rings

use ui::{Argument, Page}

ringsPage : Page {
    file = "rings.html"
    title = "Rings"
    language = "en"
    entry = rings
    arguments = [ringsPage_parts]
}

ringsPage_parts : Argument {
    parameter = "parts"
    form = Instances
}
