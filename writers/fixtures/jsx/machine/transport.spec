spec 0.1

# The service and the transport of the synthetic machine page Machines.jsx
# (records/console-design.md D121 to D123). The service serves articles under
# api/articles: an article's machine has five states, a transition that
# stays in its state (comment), two transitions between the same two states
# in opposite directions (submit and revise) and two transitions of one pair
# of states (archive and retire), which its graph joins in one edge with
# two labels. The page reads a simulation of each type from its own route,
# GET _/machine/{type}, outside api/ as the studio's routes are (D67),
# again every 200 ms. As the studio fixture's transport, it is library
# source in spec 0.1 and checks with `.model/` alone: no JSX form writes a
# type, a route or a use.

use ui::{HttpRoutePlan, HttpUse}

# An article its authors submit, revise, comment on, approve, publish,
# archive and retire.
type Article {
    submit : () -> ()
    revise : () -> ()
    comment : () -> ()
    approve : () -> ()
    publish : () -> ()
    archive : () -> ()
    retire : () -> ()

    state : Draft | Review | Approved | Published | Archived = Draft

    Draft -> Review on submit
    Review -> Draft on revise
    Review -> Review on comment
    Review -> Approved on approve
    Approved -> Published on publish
    Published -> Archived on archive
    Published -> Archived on retire
}

# The service API (docs/e2e.md §4): Article under /api/articles.
machineApi : Api {
    collections = [["Article", "articles"]]
}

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
