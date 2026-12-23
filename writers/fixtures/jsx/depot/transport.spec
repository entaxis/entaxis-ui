spec 0.1

# The transport of the synthetic screen Depot.jsx: GET api/parcels, the
# parcels, the scans and the trips of today, every 2 s
# (records/console-design.md D220 to D222).

use ui::{HttpRoutePlan, HttpUse}

parcelRoute : HttpRoutePlan {
    name = "parcels"
    method = "GET"
    path = "api/parcels"
}

parcelList : HttpUse {
    name = "parcels"
    query = true
    opening = false
    route = parcelRoute
    answer = "yard::Parcels"
    refresh = 2s
}
