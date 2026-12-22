spec 0.1

# The transport of the synthetic screen Rings.jsx: GET api/visits, the
# visits of a day by result (records/console-design.md D181).

use ui::{HttpRoutePlan, HttpUse}

visitRoute : HttpRoutePlan {
    name = "visits"
    method = "GET"
    path = "api/visits"
}

visitList : HttpUse {
    name = "visits"
    query = true
    fields = []
    opening = false
    route = visitRoute
    answer = "List<shop::Visits>"
}
