spec 0.1

# The transport of the synthetic screen Tones.jsx: GET api/{collection}, the
# instances of a collection as the service API lists them, every 2 s
# (records/console-design.md D101); an instance's `type` is a key the page
# does not read (D109). As console/console.spec, it is library source in
# spec 0.1 and checks with `.model/` alone: no JSX form writes a route or a
# use.

use ui::{HttpRoutePlan, HttpUse}

toneInstancesRoute : HttpRoutePlan {
    name = "instances"
    method = "GET"
    path = "api/{collection}"
}

toneInstances : HttpUse {
    name = "instances"
    query = true
    fields = ["collection"]
    opening = false
    route = toneInstancesRoute
    answer = "List<ui::ServiceInstance>"
    unread = ["type"]
    refresh = 2s
}
