spec 0.1

# The page of the screen Ready.jsx, which reads the derived field `ready` of
# each gap (records/page-values-design.md §4.2, D170): the writer refuses it
# by the page, the path, the field and what is missing, an evaluated state
# of the model. A test checks it with the read unit of the screen.

package records

use ui::{Argument, Page}

readyPage : Page {
    file = "ready.html"
    title = "Ready gaps"
    entry = ready
    arguments = [readyPage_gaps]
}

readyPage_gaps : Argument {
    parameter = "gaps"
    form = Instances
}
