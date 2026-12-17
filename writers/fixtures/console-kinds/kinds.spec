spec 0.1

# Synthetic test fixture of the ui-web writer (records/console-design.md
# §5.1, console-kinds): a service model with two service types, every input
# kind the console edits (Text, Natural, Decimal, Duration, Bool, a closed
# set, an Option, a List, a Map), an event without inputs, Decimal and
# Duration fields and a type without a machine. Its `Api` serves both types
# and names their collections (spec batch 2b, S-1).

# A ticket's priority, a closed-set input.
type Priority = Low | High

# Why a ticket's event is refused.
type TicketRefusal = NotOwner | EmptyTitle | AlreadyClosed

# A ticket its owners open, estimate, quote, comment on, plan, stock,
# prioritize and close.
type Ticket {
    scope owners : List<Text> = []

    open : (actor : Text, title : Text) -> () refuses TicketRefusal
    estimate : (actor : Text, points : Natural, urgent : Bool) -> () refuses TicketRefusal
    quote : (actor : Text, cost : Decimal, effort : Duration) -> () refuses TicketRefusal
    comment : (actor : Text, remark : Option<Text>, budget : Option<Decimal>) -> () refuses TicketRefusal
    plan : (actor : Text, steps : List<Text>, costs : List<List<Decimal>>, levels : List<Priority>) -> () refuses TicketRefusal
    stock : (actor : Text, counts : Map<Text, Natural>, rates : Map<Priority, Decimal>) -> () refuses TicketRefusal
    prioritize : (actor : Text, priority : Priority) -> () refuses TicketRefusal
    close : () -> () refuses TicketRefusal

    title : Text = ""
    points : Natural = 0
    urgent : Bool = false
    priority : Priority = Low
    cost : Decimal = 0.0
    effort : Duration = 0ms

    state : Absent | Open | Closed = Absent

    Absent -> Open on open when contains(owners, open.in.actor) and open.in.title != "" set title = open.in.title
    Absent -> Absent on open refused NotOwner when not contains(owners, open.in.actor)
    Absent -> Absent on open refused EmptyTitle when contains(owners, open.in.actor) and open.in.title == ""
    Open -> Open on estimate when contains(owners, estimate.in.actor) set points = estimate.in.points, urgent = estimate.in.urgent
    Open -> Open on estimate refused NotOwner when not contains(owners, estimate.in.actor)
    Open -> Open on quote when contains(owners, quote.in.actor) set cost = quote.in.cost, effort = quote.in.effort
    Open -> Open on quote refused NotOwner when not contains(owners, quote.in.actor)
    Open -> Open on comment when contains(owners, comment.in.actor)
    Open -> Open on comment refused NotOwner when not contains(owners, comment.in.actor)
    Open -> Open on plan when contains(owners, plan.in.actor)
    Open -> Open on plan refused NotOwner when not contains(owners, plan.in.actor)
    Open -> Open on stock when contains(owners, stock.in.actor)
    Open -> Open on stock refused NotOwner when not contains(owners, stock.in.actor)
    Open -> Open on prioritize when contains(owners, prioritize.in.actor) set priority = prioritize.in.priority
    Open -> Open on prioritize refused NotOwner when not contains(owners, prioritize.in.actor)
    Open -> Closed on close
    Closed -> Closed on close refused AlreadyClosed
}

# A note without a machine: its events have no transitions.
type Note {
    text : Text = ""
    pinned : Bool = false

    write : (text : Text, pinned : Bool) -> ()
}

t1 : Ticket {
    owners = ["ann", "ben"]
}

t2 : Ticket {
    owners = ["ann"]
}

n1 : Note {
    text = "first"
}

# The service API (docs/e2e.md §4): Ticket under /api/tickets, Note under
# /api/notes.
kindsApi : Api {
    collections = [["Ticket", "tickets"], ["Note", "notes"]]
}
