spec 0.1

# The page of the synthetic screen Dependents.jsx, which the reader writes as
# the component `dependents` of the package `hub`; it takes every part of the
# model beside it.

package hub

use ui::{Argument, Page}

dependentsPage : Page {
    file = "hub.html"
    title = "Neighbours"
    language = "en"
    entry = dependents
    arguments = [dependentsPage_parts]
}

dependentsPage_parts : Argument {
    parameter = "parts"
    form = Instances
}
