spec 0.1

# The service of the synthetic marks page Marks.jsx (records/console-design.md
# D168, D169). The service serves tasks under api/tasks: a task's machine has
# four states, seven transitions that stay in Active, which its graph joins
# in one self-loop of seven labels, and two transitions into Deleted. The
# page reads no data: it draws the machine when it is built and marks it
# with values the service's model gives then. As the machine fixture's
# transport, it is library source in spec 0.1 and checks with `.model/`
# alone: no JSX form writes a type or a route.

# A task its members open, rename, note, tag, untag, assign, schedule,
# estimate, complete, reopen and delete.
type Task {
    open : () -> ()
    rename : () -> ()
    note : () -> ()
    tag : () -> ()
    untag : () -> ()
    assign : () -> ()
    schedule : () -> ()
    estimate : () -> ()
    complete : () -> ()
    reopen : () -> ()
    delete : () -> ()

    state : Absent | Active | Done | Deleted = Absent

    Absent -> Active on open
    Active -> Active on rename
    Active -> Active on note
    Active -> Active on tag
    Active -> Active on untag
    Active -> Active on assign
    Active -> Active on schedule
    Active -> Active on estimate
    Active -> Done on complete
    Done -> Active on reopen
    Active -> Deleted on delete
    Done -> Deleted on delete
}

# The service API (docs/e2e.md §4): Task under /api/tasks.
marksApi : Api {
    collections = [["Task", "tasks"]]
}
