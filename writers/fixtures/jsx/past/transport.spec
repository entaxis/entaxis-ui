spec 0.1

# The transport of the synthetic screen Past.jsx: GET api/visits, the visits
# of today and those of the days before, every 2 s (records/console-design.md
# D219).

use ui::{HttpRoutePlan, HttpUse}

visitRoute : HttpRoutePlan {
    name = "visits"
    method = "GET"
    path = "api/visits"
}

visitPast : HttpUse {
    name = "visits"
    query = true
    opening = false
    route = visitRoute
    answer = "shop::Visits"
    refresh = 2s
}
