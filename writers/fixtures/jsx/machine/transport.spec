spec 0.1

# The transport of the synthetic machine page Machines.jsx
# (records/console-design.md D121 to D123), whose service is service.spec.
# The page reads a simulation of each type from its own route,
# GET _/machine/{type}, outside api/ as the studio's routes are (D67),
# again every 200 ms. As the studio fixture's transport, it is library
# source in spec 0.1 and checks with `.model/` alone: no JSX form writes a
# type, a route or a use.

use ui::{HttpRoutePlan, HttpUse}

# A simulation of one type, as GET _/machine/{type} answers it: the state
# it is in, the indices of the transitions enabled there, the index of the
# transition its last step took, absent before the first step, and the
# indices of the transitions whose guard cannot be decided there and of
# those whose guard stopped with an error (records/console-design.md D168).
type MachineSim {
    state : Text = ""
    enabled : List<Natural> = []
    taken : Option<Natural>
    maybe : List<Natural> = []
    failing : List<Natural> = []
}

machineSimRoute : HttpRoutePlan {
    name = "sim"
    method = "GET"
    path = "_/machine/{type}"
}

machineSim : HttpUse {
    name = "sim"
    query = true
    fields = ["type"]
    opening = false
    route = machineSimRoute
    answer = "MachineSim"
    refresh = 200ms
}
