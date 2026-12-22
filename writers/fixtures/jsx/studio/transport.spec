spec 0.1

# The transport of the synthetic studio screen Studio.jsx: the routes the
# studio serves itself, under `_/studio` (records/console-design.md D67,
# spec docs/routes.md rev 2, adr-0046 "Any path"): GET _/studio/types, the
# types it serves, and GET _/studio/sim/{type}, a simulation of one type,
# its path holding the field `type` the screen's Query gives, and POST
# _/studio/forget, which drops the first type and has the types and the
# simulations read again (D207). As
# console/console.spec, it is library source in spec 0.1 and checks with
# `.model/` alone: no JSX form writes a route or a use.

use ui::{Action, HttpRoutePlan, HttpUse}

# A type the studio serves, as GET _/studio/types lists it.
type StudioType {
    name : Text

    check name != ""
    # Open: the name identifies a type among the types of a list. Needs a
    # rule over each list that holds the records; a rule over all instances
    # of the type is another rule.
    check identity(name)
}

# A simulation of one type, as GET _/studio/sim/{type} answers it: the
# steps it ran and the state it ended in.
type StudioSim {
    steps : Natural = 0
    state : Text = ""
}

studioTypesRoute : HttpRoutePlan {
    name = "types"
    method = "GET"
    path = "_/studio/types"
}

studioTypes : HttpUse {
    name = "types"
    query = true
    opening = false
    route = studioTypesRoute
    answer = "List<StudioType>"
    after = [studioForgetUse]
}

studioSimRoute : HttpRoutePlan {
    name = "sim"
    method = "GET"
    path = "_/studio/sim/{type}"
}

studioSim : HttpUse {
    name = "sim"
    query = true
    fields = ["type"]
    opening = false
    route = studioSimRoute
    answer = "StudioSim"
    after = [studioForgetUse]
}

studioForgetRoute : HttpRoutePlan {
    name = "forget"
    method = "POST"
    path = "_/studio/forget"
}

studioForgetUse : HttpUse {
    name = "forget"
    query = false
    fields = []
    opening = false
    route = studioForgetRoute
    answer = "List<StudioType>"
    timeout = 10s
}

studioForget : Action {
    name = "studioForget"
    transport = studioForgetUse
}
