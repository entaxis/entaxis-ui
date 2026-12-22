spec 0.1

# The live scopes a screen binds: the answers of a Query and the
# submissions of a form. The runtime drives each scope's phase by the
# transitions below; the screens read its fields. A scope whose node is
# removed is disposed, and an answer after that is refused (§8).

package ui

# What a Query binds under its `as` name: the last answer of its HttpUse and
# the phase of the current read. A read that fails keeps the last data, so
# the screen keeps the previous valid view (entaxis-ui.md §4); `data` is
# absent until the first answer. `error` is the reason of a failure, the
# Query's message of its case filled with its machine values
# (records/console-design.md D83), and empty in every other phase but
# Disposed.
type Loaded<T> {
    phase : Loading | Ready | Failed | Disposed = Loading
    data : Option<T>
    error : Text = ""

    answered : (data : T) -> ()
    failed : (error : Text) -> ()
    dispose : () -> ()

    Loading -> Ready on answered set data = answered.in.data, error = ""
    Ready -> Ready on answered set data = answered.in.data, error = ""
    Failed -> Ready on answered set data = answered.in.data, error = ""
    Loading -> Failed on failed set error = failed.in.error
    Ready -> Failed on failed set error = failed.in.error
    Failed -> Failed on failed set error = failed.in.error
    Loading -> Disposed on dispose
    Ready -> Disposed on dispose
    Failed -> Disposed on dispose

    require phase == Failed implies error != ""
    require phase == Loading or phase == Ready implies error == ""
}

# What a form binds under its `as` name (Element.as): the phase of its last
# submission, the answer of the last answered one, the reason of a failure,
# the form's message of its case (Semantics.messages, records/console-design.md
# D83), and, when the service stopped the step with a named run error (adr-0044,
# run.md rev 5: 500 `{code: "run-error", error, runError}`), that run
# error's own code, such as `number-overflow`; empty for any other failure.
# `note` is the form's message `unknown` when the page does not know what became
# of a request, and `repeated` when the answer came to a request sent before
# under the key the form kept (records/console-design.md D208); else empty.
# A submission is an activation of the §8 protocol of `Offer`: refused while
# one is pending (concurrency Exclusive); a failure, also one whose
# outcome is unknown, is reconciled by the reload of each source whose
# `after` names the action. The draft is the values of the form's controls
# by their `field` (Element.field), each a value of the type its control
# edits (the built-in type Value, spec batch 2b), read when the form is
# submitted and sent as the action's arguments.
type FormScope<A> {
    phase : Idle | Pending | Answered | Failed | Disposed = Idle
    draft : Map<Text, Value> = []
    answer : Option<A>
    error : Text = ""
    runError : Text = ""
    note : Text = ""

    submit : () -> () refuses OfferRefusal
    answered : (data : A, note : Text) -> ()
    failed : (error : Text, runError : Text, note : Text) -> ()
    dispose : () -> ()

    Idle -> Pending on submit
    Answered -> Pending on submit set note = ""
    Failed -> Pending on submit set error = "", runError = "", note = ""
    Pending -> Pending on submit refused Busy
    Pending -> Answered on answered set answer = answered.in.data, note = answered.in.note
    Pending -> Failed on failed set error = failed.in.error, runError = failed.in.runError, note = failed.in.note
    Idle -> Disposed on dispose
    Pending -> Disposed on dispose
    Answered -> Disposed on dispose
    Failed -> Disposed on dispose

    require phase == Failed implies error != ""
    require phase == Idle or phase == Pending or phase == Answered implies error == ""
    require phase == Idle or phase == Pending or phase == Answered implies runError == ""
    require phase == Idle or phase == Pending implies note == ""
}
