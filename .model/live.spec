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
