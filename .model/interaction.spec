spec 0.1

# Interactions (entaxis-ui.md §8): event bindings, and the policies of
# 0.6.x as events and guarded transitions. A `require` here is a state
# invariant the executors hold after every step.

package ui

# The event of an element that invokes an action. Its JSX attribute is `on`
# and the member, an action call with named arguments on a portable kind:
# `onSubmit={fireEvent(id: instance.name)}`, `onPress`, `onChange`.
type UiEvent = Press | Submit | Change

# Whether an action may run again while a request of it is pending.
type Concurrency = Exclusive | Concurrent

# A host operation an element may request; the host derives the principal,
# rechecks permission and applies its concurrency policy (§8). `transport`
# is the HTTP use that carries the request, for a front end that calls its
# service directly; `run` and `command` start or stop the page's run of a
# program instead (records/run-host-design.md §3.1).
type Action {
    name : Text
    parameters : List<Parameter> = []
    transport : Option<HttpUse>
    run : Option<ProgramRun>
    command : Option<RunCommand>

    check name != ""
    check unique(parameters)
    # Open: a transport is a command whose inputs are the action's
    # parameters: not transport.query, and the parameter names are
    # transport.fields. Needs paths through `Option` (transport.query,
    # transport.fields).
    check commandTransport(parameters, transport)
    # Open: an action has a transport or a run, never both; it has a
    # command exactly when it has a run; an action on a run takes no
    # parameters (records/run-host-design.md §3.1). Needs `present` and
    # `absent` evaluated at check time.
    check runAction(transport, run, command, parameters)
}

# An event of an element bound to an action with typed arguments, each named
# by the parameter it fills (§5 EventBinding).
type EventBinding {
    event : UiEvent = Press
    action : Action
    arguments : List<Argument> = []
    concurrency : Concurrency = Exclusive

    check unique(arguments)
    # One argument per parameter of the action.
    check all a in arguments : contains(action.parameters.name, a.parameter)
    check all p in action.parameters : count(arguments.parameter, p.name) == 1
}

# Whether an offer can be taken (§8: unavailable and unknown are distinct;
# unknown disables submission and offers a refresh path).
type OfferState = Available | Unavailable | Unknown

# Why an activation is refused.
type OfferRefusal = NotAvailable | Stale | Busy

# An offer rendered against a known state revision (0.6.x BorrowView), and
# the interaction protocol of §8: an activation captures the revision and
# disables repeat submission while pending; success and conflict project the
# new public state, a rejection gives a permitted message, a timeout leaves
# the outcome unknown until it is reconciled, and responses after disposal
# are refused.
type Offer {
    subject : Text
    availability : OfferState = Unknown
    message : Text = ""
    revision : Natural = 0
    label : Text
    action : Action
    phase : Shown | Pending | Unsettled | Disposed = Shown
    derived enabled : Bool = phase == Shown and availability == Available and subject != ""

    activate : (revision : Natural) -> () refuses OfferRefusal
    succeeded : (revision : Natural, availability : OfferState, message : Text) -> ()
    conflicted : (revision : Natural, availability : OfferState, message : Text) -> ()
    rejected : (message : Text) -> ()
    timedOut : () -> ()
    reconciled : (revision : Natural, availability : OfferState, message : Text) -> ()
    refreshed : (revision : Natural, availability : OfferState, message : Text) -> ()
    dispose : () -> ()

    Shown -> Pending on activate when enabled and activate.in.revision == revision
    Shown -> Shown on activate refused NotAvailable when not enabled
    Shown -> Shown on activate refused Stale when enabled and activate.in.revision != revision
    Pending -> Pending on activate refused Busy
    Unsettled -> Unsettled on activate refused Busy
    Pending -> Shown on succeeded set revision = succeeded.in.revision, availability = succeeded.in.availability, message = succeeded.in.message
    Pending -> Shown on conflicted set revision = conflicted.in.revision, availability = conflicted.in.availability, message = conflicted.in.message
    Pending -> Shown on rejected set message = rejected.in.message
    Pending -> Unsettled on timedOut
    Unsettled -> Shown on reconciled set revision = reconciled.in.revision, availability = reconciled.in.availability, message = reconciled.in.message
    Shown -> Shown on refreshed set revision = refreshed.in.revision, availability = refreshed.in.availability, message = refreshed.in.message
    Shown -> Disposed on dispose
    Pending -> Disposed on dispose
    Unsettled -> Disposed on dispose

    require phase == Pending or phase == Unsettled implies availability == Available
    # Open: two readers activating the same offer yield exactly one effect
    # (§8 race fixture). A property of concurrent activations at run time:
    # needs a rule over several instances that executors evaluate; a check
    # over all instances is read at check time only.
    require oneEffectPerOffer(subject, revision)
}

# The logical focus destination after a presentation change.
type PanelFocus = Keep | Trigger | Panel

# A persistent panel and its transient presentation (0.6.x PanelMode,
# PanelEvent, PanelFocus, panel_change and disclosure_change). The target
# reports a change of the available space (dock, compact) apart from user
# actions (activate, escape, leave); `current` is where focus is when the
# event arrives; `focus` is the focus effect of the last change. Resizing
# inside one layout keeps the choice; resizing moves focus before hiding its
# owner; a dismissal after leaving never takes focus back.
type Panel {
    mode : Docked | Closed | Opened = Docked
    focus : PanelFocus = Keep

    dock : (current : PanelFocus) -> ()
    compact : (current : PanelFocus) -> ()
    activate : (current : PanelFocus) -> ()
    escape : (current : PanelFocus) -> ()
    leave : (current : PanelFocus) -> ()

    Docked -> Docked on dock when dock.in.current == Trigger set focus = Panel
    Docked -> Docked on dock when dock.in.current != Trigger set focus = Keep
    Closed -> Docked on dock when dock.in.current == Trigger set focus = Panel
    Closed -> Docked on dock when dock.in.current != Trigger set focus = Keep
    Opened -> Docked on dock when dock.in.current == Trigger set focus = Panel
    Opened -> Docked on dock when dock.in.current != Trigger set focus = Keep
    Docked -> Closed on compact when compact.in.current == Panel set focus = Trigger
    Docked -> Closed on compact when compact.in.current != Panel set focus = Keep
    Closed -> Closed on compact when compact.in.current == Panel set focus = Trigger
    Closed -> Closed on compact when compact.in.current != Panel set focus = Keep
    Opened -> Opened on compact set focus = Keep
    Docked -> Docked on activate when activate.in.current == Trigger set focus = Panel
    Docked -> Docked on activate when activate.in.current != Trigger set focus = Keep
    Closed -> Opened on activate set focus = Panel
    Opened -> Closed on activate set focus = Trigger
    Docked -> Docked on escape when escape.in.current == Trigger set focus = Panel
    Docked -> Docked on escape when escape.in.current != Trigger set focus = Keep
    Closed -> Closed on escape set focus = Keep
    Opened -> Closed on escape set focus = Trigger
    Docked -> Docked on leave when leave.in.current == Trigger set focus = Panel
    Docked -> Docked on leave when leave.in.current != Trigger set focus = Keep
    Closed -> Closed on leave set focus = Keep
    Opened -> Closed on leave set focus = Keep

    require focus != Panel or mode != Closed
    require focus != Trigger or mode == Closed
}

# Where a menu key moves focus among the enabled commands (0.6.x MenuMove);
# the target resolves it against the current list of enabled items.
type MenuMove = First | Last | Previous | Next

# Movement among the enabled commands of an open menu, wrapping at either
# end (0.6.x MenuKey and menu_move): at an edge, up and down use the edge in
# the direction of travel. A closed menu refuses the keys; Panel decides
# when a menu opens and closes.
type Menu {
    state : Closed | Open = Closed
    move : MenuMove = First

    open : () -> ()
    close : () -> ()
    up : (atEdge : Bool) -> ()
    down : (atEdge : Bool) -> ()
    home : () -> ()
    end : () -> ()

    Closed -> Open on open set move = First
    Open -> Closed on close
    Open -> Open on down when down.in.atEdge set move = First
    Open -> Open on down when not down.in.atEdge set move = Next
    Open -> Open on up when up.in.atEdge set move = Last
    Open -> Open on up when not up.in.atEdge set move = Previous
    Open -> Open on home set move = First
    Open -> Open on end set move = Last
}

# The stable parts of a pager across page and page-size changes.
type PagerControl = Previous | Next | Size

# Where focus goes after a pager control is invoked (0.6.x pager_focus): the
# first available control of `order`. Focus stays on the invoker when it is
# available, at an endpoint it takes the reverse direction, and if one page
# remains the size control still accepts it.
type PagerFocus {
    invoked : PagerControl
    order : List<PagerControl>

    check first(order) == invoked
    check unique(order)
    check contains(order, Size)
}

pagerFromNext : PagerFocus {
    invoked = Next
    order = [Next, Previous, Size]
}

pagerFromPrevious : PagerFocus {
    invoked = Previous
    order = [Previous, Next, Size]
}

pagerFromSize : PagerFocus {
    invoked = Size
    order = [Size]
}

# Where a part of a row lives: a row editor, a toggle or an upload keeps its
# native interaction; only secondary commands belong in a menu.
type RowPart = Primary | Secondary | Field

# How many filter positions stay outside the disclosure: a filter group
# takes one position even when several of its fields are bound; search,
# pinned fields and reset stay outside it.
type FilterLayout {
    limit : Natural
    keep : Natural

    check keep <= limit
}

# The finite control decisions projected once (0.6.x DisclosurePolicy): the
# widest compact display, the compact and wide filter bars, and which row
# parts live in a menu. Its tables `edge`, `inside` and `changes` are the
# transitions of Menu and Panel.
type DisclosurePolicy {
    compact_max_width : Natural
    compact : FilterLayout
    wide : FilterLayout
    menu : Map<RowPart, Bool>
}

compactFilters : FilterLayout {
    limit = 0
    keep = 0
}

wideFilters : FilterLayout {
    limit = 4
    keep = 3
}

disclosure : DisclosurePolicy {
    compact_max_width = 600
    compact = compactFilters
    wide = wideFilters
    menu = [[Primary, false], [Secondary, true], [Field, false]]
}
