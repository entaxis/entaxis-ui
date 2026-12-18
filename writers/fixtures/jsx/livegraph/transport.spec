spec 0.1

# The transport of the synthetic live graph screen Live.jsx
# (records/console-design.md D125): a simulation that answers its machine's
# graph with its marks, as entaxis-studio's data gives each machine's
# `graph` from its route, under GET _/machine/{type}/live, outside api/ as
# the studio's routes are (D67), again every 200 ms. The graph is known at
# run time alone, so the runtime places it with ui-layout's wasm module. As
# the studio fixture's transport, it is library source in spec 0.1 and
# checks with `.model/` alone: no JSX form writes a type, a route or a use.

use ui::{HttpRoutePlan, HttpUse, StateGraph}

# A simulation of one type with its machine, as GET _/machine/{type}/live
# answers it: the machine's graph, the state it is in, the indices of the
# transitions enabled there, the index of the transition its last step
# took, absent before the first step, and the indices of the transitions
# whose guard cannot be decided there and of those whose guard stopped with
# an error (records/console-design.md D168).
type LiveSim {
    graph : StateGraph
    state : Text = ""
    enabled : List<Natural> = []
    taken : Option<Natural>
    maybe : List<Natural> = []
    failing : List<Natural> = []
}

liveSimRoute : HttpRoutePlan {
    name = "live"
    method = "GET"
    path = "_/machine/{type}/live"
}

liveSim : HttpUse {
    name = "live"
    query = true
    fields = ["type"]
    opening = false
    route = liveSimRoute
    answer = "LiveSim"
    refresh = 200ms
}
