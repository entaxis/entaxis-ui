spec 0.3

// The live scopes a screen binds: the answers of a Query and the
// submissions of a form. The runtime drives each scope's phase by the
// transitions below; the screens read its fields. A scope whose node is
// removed is disposed, and an answer after that is refused (§8).
package ui;

// What a Query binds under its `as` name: the last answer of its HttpUse and
// the phase of the current read. A read that fails keeps the last data, so
// the screen keeps the previous valid view (entaxis-ui.md §4); `data` is
// absent until the first answer. `error` is the reason of a failure, the
// Query's message of its case filled with its machine values
// (records/console-design.md D83), and empty in every other phase but
// Disposed.
#[lifted("Loaded.phase")]
enum Loaded_phase_Inline { Loading, Ready, Failed, Disposed }

#[seq(102)]
system Loaded<T> {
    state {
        #[seq(0)]
        #[lifecycle]
        phase: Loaded_phase_Inline = Loaded_phase_Inline.Loading;
    }
    state {
        #[seq(1)]
        data: T?;
    }
    state {
        #[seq(2)]
        error: String = "";
    }
    #[seq(3)]
    operation answered(data: T) {
        #[seq(0)]
        outcome _ if state.phase == Loaded_phase_Inline.Loading {
            update { phase: Loaded_phase_Inline.Ready, data: input.data, error: "" };
        }
        #[seq(1)]
        outcome _ if state.phase == Loaded_phase_Inline.Ready {
            update { data: input.data, error: "" };
        }
        #[seq(2)]
        outcome _ if state.phase == Loaded_phase_Inline.Failed {
            update { phase: Loaded_phase_Inline.Ready, data: input.data, error: "" };
        }
    }
    #[seq(4)]
    operation failed(error: String) {
        #[seq(3)]
        outcome _ if state.phase == Loaded_phase_Inline.Loading {
            update { phase: Loaded_phase_Inline.Failed, error: input.error };
        }
        #[seq(4)]
        outcome _ if state.phase == Loaded_phase_Inline.Ready {
            update { phase: Loaded_phase_Inline.Failed, error: input.error };
        }
        #[seq(5)]
        outcome _ if state.phase == Loaded_phase_Inline.Failed {
            update { error: input.error };
        }
    }
    #[seq(5)]
    operation dispose() {
        #[seq(6)]
        outcome _ if state.phase == Loaded_phase_Inline.Loading {
            update { phase: Loaded_phase_Inline.Disposed };
        }
        #[seq(7)]
        outcome _ if state.phase == Loaded_phase_Inline.Ready {
            update { phase: Loaded_phase_Inline.Disposed };
        }
        #[seq(8)]
        outcome _ if state.phase == Loaded_phase_Inline.Failed {
            update { phase: Loaded_phase_Inline.Disposed };
        }
    }
    invariant !(state.phase == Loaded_phase_Inline.Failed) || state.error != "";
    invariant !(state.phase == Loaded_phase_Inline.Loading || state.phase == Loaded_phase_Inline.Ready) || state.error == "";
}

// What a form binds under its `as` name (Element.as): the phase of its last
// submission, the answer of the last answered one, the reason of a failure,
// the form's message of its case (Semantics.messages, records/console-design.md
// D83), and, when the service stopped the step with a named run error (adr-0044,
// run.md rev 5: 500 `{code: "run-error", error, runError}`), that run
// error's own code, such as `number-overflow`; empty for any other failure.
// `note` is the form's message `unknown` when the page does not know what became
// of a request, and `repeated` when the answer came to a request sent before
// under the key the form kept (records/console-design.md D208); else empty.
// A submission is an activation of the §8 protocol of `Offer`: refused while
// one is pending (concurrency Exclusive); a failure, also one whose
// outcome is unknown, is reconciled by the reload of each source whose
// `after` names the action. The draft is the values of the form's controls
// by their `field` (Element.field), each a value of the type its control
// edits (the built-in type Value, spec batch 2b), read when the form is
// submitted and sent as the action's arguments.
#[lifted("FormScope.phase")]
enum FormScope_phase_Inline { Idle, Pending, Answered, Failed, Disposed }

#[seq(103)]
system FormScope<A> {
    state {
        #[seq(0)]
        #[lifecycle]
        phase: FormScope_phase_Inline = FormScope_phase_Inline.Idle;
    }
    state {
        #[seq(1)]
        #[default({})]
        draft: Map<String, Any>;
    }
    state {
        #[seq(2)]
        answer: A?;
    }
    state {
        #[seq(3)]
        error: String = "";
    }
    state {
        #[seq(4)]
        runError: String = "";
    }
    state {
        #[seq(5)]
        note: String = "";
    }
    #[seq(6)]
    #[refuses(OfferRefusal)]
    operation submit() {
        #[seq(3)]
        require !(state.phase == FormScope_phase_Inline.Pending) else Busy;
        #[seq(0)]
        outcome _ if state.phase == FormScope_phase_Inline.Idle {
            update { phase: FormScope_phase_Inline.Pending };
        }
        #[seq(1)]
        outcome _ if state.phase == FormScope_phase_Inline.Answered {
            update { phase: FormScope_phase_Inline.Pending, note: "" };
        }
        #[seq(2)]
        outcome _ if state.phase == FormScope_phase_Inline.Failed {
            update { phase: FormScope_phase_Inline.Pending, error: "", runError: "", note: "" };
        }
    }
    #[seq(7)]
    operation answered(data: A, note: String) {
        #[seq(4)]
        outcome _ if state.phase == FormScope_phase_Inline.Pending {
            update { phase: FormScope_phase_Inline.Answered, answer: input.data, note: input.note };
        }
    }
    #[seq(8)]
    operation failed(error: String, runError: String, note: String) {
        #[seq(5)]
        outcome _ if state.phase == FormScope_phase_Inline.Pending {
            update { phase: FormScope_phase_Inline.Failed, error: input.error, runError: input.runError, note: input.note };
        }
    }
    #[seq(9)]
    operation dispose() {
        #[seq(6)]
        outcome _ if state.phase == FormScope_phase_Inline.Idle {
            update { phase: FormScope_phase_Inline.Disposed };
        }
        #[seq(7)]
        outcome _ if state.phase == FormScope_phase_Inline.Pending {
            update { phase: FormScope_phase_Inline.Disposed };
        }
        #[seq(8)]
        outcome _ if state.phase == FormScope_phase_Inline.Answered {
            update { phase: FormScope_phase_Inline.Disposed };
        }
        #[seq(9)]
        outcome _ if state.phase == FormScope_phase_Inline.Failed {
            update { phase: FormScope_phase_Inline.Disposed };
        }
    }
    invariant !(state.phase == FormScope_phase_Inline.Failed) || state.error != "";
    invariant !(state.phase == FormScope_phase_Inline.Idle || state.phase == FormScope_phase_Inline.Pending || state.phase == FormScope_phase_Inline.Answered) || state.error == "";
    invariant !(state.phase == FormScope_phase_Inline.Idle || state.phase == FormScope_phase_Inline.Pending || state.phase == FormScope_phase_Inline.Answered) || state.runError == "";
    invariant !(state.phase == FormScope_phase_Inline.Idle || state.phase == FormScope_phase_Inline.Pending) || state.note == "";
}

// What a Program scope binds under its `as` name (records/run-host-design.md
// §2): the phase of the page's run of its ProgramRun, the exit status once it
// ended, the primitive whose refusal ended it, the scope's message of the
// failure or the end (records/console-design.md D83), the last `keep` lines
// of its output with the count of those dropped before them, and the
// listeners the run holds, and the requirement keys its host admitted open
// (entaxis-host docs/web-host.md §4, `admitted`: a program whose names the
// host could not derive, admitted by the grant without them). The run is the
// page's: two scopes of one
// ProgramRun show one run, and a scope that is disposed leaves it running.
// `wrote` and `listened` give the whole new window and list, so no update
// appends. A start after the end starts a new run with a fresh state and an
// empty log.
#[lifted("RunState.phase")]
enum RunState_phase_Inline { Idle, Starting, Running, Stopping, Ended, Failed }

#[seq(104)]
system RunState {
    state {
        #[seq(0)]
        #[lifecycle]
        phase: RunState_phase_Inline = RunState_phase_Inline.Idle;
    }
    state {
        #[seq(1)]
        status: Natural = 0;
    }
    state {
        #[seq(2)]
        refusal: String = "";
    }
    state {
        #[seq(3)]
        error: String = "";
    }
    state {
        #[seq(4)]
        #[default([])]
        output: List<OutputLine>;
    }
    state {
        #[seq(5)]
        dropped: Natural = 0;
    }
    state {
        #[seq(6)]
        #[default([])]
        listening: List<String>;
    }
    state {
        #[seq(7)]
        #[default([])]
        open: List<String>;
    }
    #[seq(8)]
    operation start() {
        #[seq(0)]
        outcome _ if state.phase == RunState_phase_Inline.Idle {
            update { phase: RunState_phase_Inline.Starting };
        }
        #[seq(1)]
        outcome _ if state.phase == RunState_phase_Inline.Ended {
            update { phase: RunState_phase_Inline.Starting, status: spec01::natural(0), refusal: "", error: "", output: [], dropped: spec01::natural(0), listening: [], open: [] };
        }
        #[seq(2)]
        outcome _ if state.phase == RunState_phase_Inline.Failed {
            update { phase: RunState_phase_Inline.Starting, error: "", output: [], dropped: spec01::natural(0), listening: [], open: [] };
        }
    }
    #[seq(9)]
    operation started() {
        #[seq(3)]
        outcome _ if state.phase == RunState_phase_Inline.Starting {
            update { phase: RunState_phase_Inline.Running };
        }
    }
    #[seq(10)]
    operation listened(names: List<String>) {
        #[seq(7)]
        outcome _ if state.phase == RunState_phase_Inline.Running {
            update { listening: input.names };
        }
    }
    #[seq(11)]
    operation admitted(open: List<String>) {
        #[seq(8)]
        outcome _ if state.phase == RunState_phase_Inline.Running {
            update { open: input.open };
        }
    }
    #[seq(12)]
    operation wrote(output: List<OutputLine>, dropped: Natural) {
        #[seq(9)]
        outcome _ if state.phase == RunState_phase_Inline.Starting {
            update { output: input.output, dropped: input.dropped };
        }
        #[seq(10)]
        outcome _ if state.phase == RunState_phase_Inline.Running {
            update { output: input.output, dropped: input.dropped };
        }
        #[seq(11)]
        outcome _ if state.phase == RunState_phase_Inline.Stopping {
            update { output: input.output, dropped: input.dropped };
        }
    }
    #[seq(13)]
    operation stop() {
        #[seq(12)]
        outcome _ if state.phase == RunState_phase_Inline.Running {
            update { phase: RunState_phase_Inline.Stopping };
        }
    }
    #[seq(14)]
    operation ended(status: Natural, refusal: String, error: String) {
        #[seq(13)]
        outcome _ if state.phase == RunState_phase_Inline.Running {
            update { phase: RunState_phase_Inline.Ended, status: input.status, refusal: input.refusal, error: input.error };
        }
        #[seq(14)]
        outcome _ if state.phase == RunState_phase_Inline.Stopping {
            update { phase: RunState_phase_Inline.Ended, status: input.status, refusal: input.refusal, error: input.error };
        }
    }
    #[seq(15)]
    operation failed(error: String) {
        #[seq(4)]
        outcome _ if state.phase == RunState_phase_Inline.Starting {
            update { phase: RunState_phase_Inline.Failed, error: input.error };
        }
        #[seq(5)]
        outcome _ if state.phase == RunState_phase_Inline.Running {
            update { phase: RunState_phase_Inline.Failed, error: input.error };
        }
        #[seq(6)]
        outcome _ if state.phase == RunState_phase_Inline.Stopping {
            update { phase: RunState_phase_Inline.Failed, error: input.error };
        }
    }
    invariant !(state.phase == RunState_phase_Inline.Failed) || state.error != "";
    invariant !(state.phase == RunState_phase_Inline.Idle || state.phase == RunState_phase_Inline.Starting || state.phase == RunState_phase_Inline.Running || state.phase == RunState_phase_Inline.Stopping) || state.error == "" && state.refusal == "";
}

// The times a page measures of itself (records/console-design.md D212), in
// milliseconds with one digit after the point, each absent until it is known:
// from the start of the navigation to the end of the load event, `load`, and
// to the end of the first render of an answer, `firstRender`; how long the last
// render took, `lastRender`; and the number of renders. A render of an answer is
// the runtime's update of the page after a read or a command was answered or
// failed, without the layout and the paint of the browser after it.
#[seq(146)]
struct PageTimes {
    load: String?;
    firstRender: String?;
    lastRender: String?;
    #[default(0)]
    renders: Natural;
}
