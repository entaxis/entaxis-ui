spec 0.3

// Interactions (entaxis-ui.md §8): event bindings, and the policies of
// 0.6.x as events and guarded transitions. A `require` here is a state
// invariant the executors hold after every step.
package ui;

// The event of an element that invokes an action. Its JSX attribute is `on`
// and the member, an action call with named arguments on a portable kind:
// `onSubmit={fireEvent(id: instance.name)}`, `onPress`, `onChange`.
#[seq(40)]
enum UiEvent { Press, Submit, Change }

// Whether an action may run again while a request of it is pending.
#[seq(41)]
enum Concurrency { Exclusive, Concurrent }

// A host operation an element may request; the host derives the principal,
// rechecks permission and applies its concurrency policy (§8). `transport`
// is the HTTP use that carries the request, for a front end that calls its
// service directly; `run` and `command` start or stop the page's run of a
// program instead (records/run-host-design.md §3.1).
// Open: a transport is a command whose inputs are the action's
// parameters: not transport.query, and the parameter names are
// transport.fields. Needs paths through `Option` (transport.query,
// transport.fields).
// Open: an action has a transport or a run, never both; it has a
// command exactly when it has a run; an action on a run takes no
// parameters (records/run-host-design.md §3.1). Needs `present` and
// `absent` evaluated at check time.
#[undeclared]
fn commandTransport(parameters: List<Parameter>, transport: HttpUse?) -> Bool;

#[undeclared]
fn runAction(transport: HttpUse?, run: ProgramRun?, command: RunCommand?, parameters: List<Parameter>) -> Bool;

#[seq(42)]
#[rules([
self.name != "",
spec01::unique(self.parameters),
commandTransport(self.parameters, self.transport),
runAction(self.transport, self.run, self.command, self.parameters)
])]
struct Action {
    name: String;
    #[default([])]
    parameters: List<Parameter>;
    transport: HttpUse?;
    run: ProgramRun?;
    command: RunCommand?;
}

// An event of an element bound to an action with typed arguments, each named
// by the parameter it fills (§5 EventBinding).
// One argument per parameter of the action.
#[seq(43)]
#[rules([
spec01::unique(self.arguments),
all(self.arguments, |a| spec01::contains(map(self.action.parameters, |item| item.name), a.parameter)),
all(self.action.parameters, |p| spec01::count(map(self.arguments, |item| item.parameter), p.name) == spec01::natural(1))
])]
struct EventBinding {
    #[default(UiEvent.Press)]
    event: UiEvent;
    action: Action;
    #[default([])]
    arguments: List<Argument>;
    #[default(Concurrency.Exclusive)]
    concurrency: Concurrency;
}

// Whether an offer can be taken (§8: unavailable and unknown are distinct;
// unknown disables submission and offers a refresh path).
#[seq(44)]
enum OfferState { Available, Unavailable, Unknown }

// Why an activation is refused.
#[seq(45)]
enum OfferRefusal { NotAvailable, Stale, Busy }

// An offer rendered against a known state revision (0.6.x BorrowView), and
// the interaction protocol of §8: an activation captures the revision and
// disables repeat submission while pending; success and conflict project the
// new public state, a rejection gives a permitted message, a timeout leaves
// the outcome unknown until it is reconciled, and responses after disposal
// are refused.
// Open: two readers activating the same offer yield exactly one effect
// (§8 race fixture). A property of concurrent activations at run time:
// needs a rule over several instances that executors evaluate; a check
// over all instances is read at check time only.
#[undeclared]
fn oneEffectPerOffer(subject: String, revision: Natural) -> Bool;

#[lifted("Offer.phase")]
enum Offer_phase_Inline { Shown, Pending, Unsettled, Disposed }

#[seq(46)]
system Offer {
    state {
        #[seq(0)]
        subject: String;
    }
    state {
        #[seq(1)]
        availability: OfferState = OfferState.Unknown;
    }
    state {
        #[seq(2)]
        message: String = "";
    }
    state {
        #[seq(3)]
        revision: Natural = 0;
    }
    state {
        #[seq(4)]
        label: String;
    }
    state {
        #[seq(5)]
        action: Action;
    }
    state {
        #[seq(6)]
        #[lifecycle]
        phase: Offer_phase_Inline = Offer_phase_Inline.Shown;
    }
    #[seq(7)]
    let enabled: Bool = state.phase == Offer_phase_Inline.Shown && state.availability == OfferState.Available && state.subject != "";
    #[seq(8)]
    #[refuses(OfferRefusal)]
    operation activate(revision: Natural) {
        #[seq(1)]
        require !(state.phase == Offer_phase_Inline.Shown && !let.enabled) else NotAvailable;
        #[seq(2)]
        require !(state.phase == Offer_phase_Inline.Shown && (let.enabled && input.revision != state.revision)) else Stale;
        #[seq(3)]
        require !(state.phase == Offer_phase_Inline.Pending) else Busy;
        #[seq(4)]
        require !(state.phase == Offer_phase_Inline.Unsettled) else Busy;
        #[seq(0)]
        outcome _ if state.phase == Offer_phase_Inline.Shown, let.enabled && input.revision == state.revision {
            update { phase: Offer_phase_Inline.Pending };
        }
    }
    #[seq(9)]
    operation succeeded(revision: Natural, availability: OfferState, message: String) {
        #[seq(5)]
        outcome _ if state.phase == Offer_phase_Inline.Pending {
            update { phase: Offer_phase_Inline.Shown, revision: input.revision, availability: input.availability, message: input.message };
        }
    }
    #[seq(10)]
    operation conflicted(revision: Natural, availability: OfferState, message: String) {
        #[seq(6)]
        outcome _ if state.phase == Offer_phase_Inline.Pending {
            update { phase: Offer_phase_Inline.Shown, revision: input.revision, availability: input.availability, message: input.message };
        }
    }
    #[seq(11)]
    operation rejected(message: String) {
        #[seq(7)]
        outcome _ if state.phase == Offer_phase_Inline.Pending {
            update { phase: Offer_phase_Inline.Shown, message: input.message };
        }
    }
    #[seq(12)]
    operation timedOut() {
        #[seq(8)]
        outcome _ if state.phase == Offer_phase_Inline.Pending {
            update { phase: Offer_phase_Inline.Unsettled };
        }
    }
    #[seq(13)]
    operation reconciled(revision: Natural, availability: OfferState, message: String) {
        #[seq(9)]
        outcome _ if state.phase == Offer_phase_Inline.Unsettled {
            update { phase: Offer_phase_Inline.Shown, revision: input.revision, availability: input.availability, message: input.message };
        }
    }
    #[seq(14)]
    operation refreshed(revision: Natural, availability: OfferState, message: String) {
        #[seq(10)]
        outcome _ if state.phase == Offer_phase_Inline.Shown {
            update { revision: input.revision, availability: input.availability, message: input.message };
        }
    }
    #[seq(15)]
    operation dispose() {
        #[seq(11)]
        outcome _ if state.phase == Offer_phase_Inline.Shown {
            update { phase: Offer_phase_Inline.Disposed };
        }
        #[seq(12)]
        outcome _ if state.phase == Offer_phase_Inline.Pending {
            update { phase: Offer_phase_Inline.Disposed };
        }
        #[seq(13)]
        outcome _ if state.phase == Offer_phase_Inline.Unsettled {
            update { phase: Offer_phase_Inline.Disposed };
        }
    }
    invariant !(state.phase == Offer_phase_Inline.Pending || state.phase == Offer_phase_Inline.Unsettled) || state.availability == OfferState.Available;
    invariant oneEffectPerOffer(state.subject, state.revision);
}

// The logical focus destination after a presentation change.
#[seq(47)]
enum PanelFocus { Keep, Trigger, Panel }

// A persistent panel and its transient presentation (0.6.x PanelMode,
// PanelEvent, PanelFocus, panel_change and disclosure_change). The target
// reports a change of the available space (dock, compact) apart from user
// actions (activate, escape, leave); `current` is where focus is when the
// event arrives; `focus` is the focus effect of the last change. Resizing
// inside one layout keeps the choice; resizing moves focus before hiding its
// owner; a dismissal after leaving never takes focus back.
#[lifted("Panel.mode")]
enum Panel_mode_Inline { Docked, Closed, Opened }

#[seq(48)]
system Panel {
    state {
        #[seq(0)]
        #[lifecycle]
        mode: Panel_mode_Inline = Panel_mode_Inline.Docked;
    }
    state {
        #[seq(1)]
        focus: PanelFocus = PanelFocus.Keep;
    }
    #[seq(2)]
    operation dock(current: PanelFocus) {
        #[seq(0)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current == PanelFocus.Trigger {
            update { focus: PanelFocus.Panel };
        }
        #[seq(1)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current != PanelFocus.Trigger {
            update { focus: PanelFocus.Keep };
        }
        #[seq(2)]
        outcome _ if state.mode == Panel_mode_Inline.Closed, input.current == PanelFocus.Trigger {
            update { mode: Panel_mode_Inline.Docked, focus: PanelFocus.Panel };
        }
        #[seq(3)]
        outcome _ if state.mode == Panel_mode_Inline.Closed, input.current != PanelFocus.Trigger {
            update { mode: Panel_mode_Inline.Docked, focus: PanelFocus.Keep };
        }
        #[seq(4)]
        outcome _ if state.mode == Panel_mode_Inline.Opened, input.current == PanelFocus.Trigger {
            update { mode: Panel_mode_Inline.Docked, focus: PanelFocus.Panel };
        }
        #[seq(5)]
        outcome _ if state.mode == Panel_mode_Inline.Opened, input.current != PanelFocus.Trigger {
            update { mode: Panel_mode_Inline.Docked, focus: PanelFocus.Keep };
        }
    }
    #[seq(3)]
    operation compact(current: PanelFocus) {
        #[seq(6)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current == PanelFocus.Panel {
            update { mode: Panel_mode_Inline.Closed, focus: PanelFocus.Trigger };
        }
        #[seq(7)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current != PanelFocus.Panel {
            update { mode: Panel_mode_Inline.Closed, focus: PanelFocus.Keep };
        }
        #[seq(8)]
        outcome _ if state.mode == Panel_mode_Inline.Closed, input.current == PanelFocus.Panel {
            update { focus: PanelFocus.Trigger };
        }
        #[seq(9)]
        outcome _ if state.mode == Panel_mode_Inline.Closed, input.current != PanelFocus.Panel {
            update { focus: PanelFocus.Keep };
        }
        #[seq(10)]
        outcome _ if state.mode == Panel_mode_Inline.Opened {
            update { focus: PanelFocus.Keep };
        }
    }
    #[seq(4)]
    operation activate(current: PanelFocus) {
        #[seq(11)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current == PanelFocus.Trigger {
            update { focus: PanelFocus.Panel };
        }
        #[seq(12)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current != PanelFocus.Trigger {
            update { focus: PanelFocus.Keep };
        }
        #[seq(13)]
        outcome _ if state.mode == Panel_mode_Inline.Closed {
            update { mode: Panel_mode_Inline.Opened, focus: PanelFocus.Panel };
        }
        #[seq(14)]
        outcome _ if state.mode == Panel_mode_Inline.Opened {
            update { mode: Panel_mode_Inline.Closed, focus: PanelFocus.Trigger };
        }
    }
    #[seq(5)]
    operation escape(current: PanelFocus) {
        #[seq(15)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current == PanelFocus.Trigger {
            update { focus: PanelFocus.Panel };
        }
        #[seq(16)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current != PanelFocus.Trigger {
            update { focus: PanelFocus.Keep };
        }
        #[seq(17)]
        outcome _ if state.mode == Panel_mode_Inline.Closed {
            update { focus: PanelFocus.Keep };
        }
        #[seq(18)]
        outcome _ if state.mode == Panel_mode_Inline.Opened {
            update { mode: Panel_mode_Inline.Closed, focus: PanelFocus.Trigger };
        }
    }
    #[seq(6)]
    operation leave(current: PanelFocus) {
        #[seq(19)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current == PanelFocus.Trigger {
            update { focus: PanelFocus.Panel };
        }
        #[seq(20)]
        outcome _ if state.mode == Panel_mode_Inline.Docked, input.current != PanelFocus.Trigger {
            update { focus: PanelFocus.Keep };
        }
        #[seq(21)]
        outcome _ if state.mode == Panel_mode_Inline.Closed {
            update { focus: PanelFocus.Keep };
        }
        #[seq(22)]
        outcome _ if state.mode == Panel_mode_Inline.Opened {
            update { mode: Panel_mode_Inline.Closed, focus: PanelFocus.Keep };
        }
    }
    invariant state.focus != PanelFocus.Panel || state.mode != Panel_mode_Inline.Closed;
    invariant state.focus != PanelFocus.Trigger || state.mode == Panel_mode_Inline.Closed;
}

// Where a menu key moves focus among the enabled commands (0.6.x MenuMove);
// the target resolves it against the current list of enabled items.
#[seq(49)]
enum MenuMove { First, Last, Previous, Next }

// Movement among the enabled commands of an open menu, wrapping at either
// end (0.6.x MenuKey and menu_move): at an edge, up and down use the edge in
// the direction of travel. A closed menu refuses the keys; Panel decides
// when a menu opens and closes.
#[lifted("Menu.state")]
enum Menu_state_Inline { Closed, Open }

#[seq(50)]
system Menu {
    state {
        #[seq(0)]
        #[lifecycle]
        state: Menu_state_Inline = Menu_state_Inline.Closed;
    }
    state {
        #[seq(1)]
        move: MenuMove = MenuMove.First;
    }
    #[seq(2)]
    operation open() {
        #[seq(0)]
        outcome _ if state.state == Menu_state_Inline.Closed {
            update { state: Menu_state_Inline.Open, move: MenuMove.First };
        }
    }
    #[seq(3)]
    operation close() {
        #[seq(1)]
        outcome _ if state.state == Menu_state_Inline.Open {
            update { state: Menu_state_Inline.Closed };
        }
    }
    #[seq(4)]
    operation up(atEdge: Bool) {
        #[seq(4)]
        outcome _ if state.state == Menu_state_Inline.Open, input.atEdge {
            update { move: MenuMove.Last };
        }
        #[seq(5)]
        outcome _ if state.state == Menu_state_Inline.Open, !input.atEdge {
            update { move: MenuMove.Previous };
        }
    }
    #[seq(5)]
    operation down(atEdge: Bool) {
        #[seq(2)]
        outcome _ if state.state == Menu_state_Inline.Open, input.atEdge {
            update { move: MenuMove.First };
        }
        #[seq(3)]
        outcome _ if state.state == Menu_state_Inline.Open, !input.atEdge {
            update { move: MenuMove.Next };
        }
    }
    #[seq(6)]
    operation home() {
        #[seq(6)]
        outcome _ if state.state == Menu_state_Inline.Open {
            update { move: MenuMove.First };
        }
    }
    #[seq(7)]
    operation end() {
        #[seq(7)]
        outcome _ if state.state == Menu_state_Inline.Open {
            update { move: MenuMove.Last };
        }
    }
}

// The stable parts of a pager across page and page-size changes.
#[seq(51)]
enum PagerControl { Previous, Next, Size }

// Where focus goes after a pager control is invoked (0.6.x pager_focus): the
// first available control of `order`. Focus stays on the invoker when it is
// available, at an endpoint it takes the reverse direction, and if one page
// remains the size control still accepts it.
#[seq(52)]
#[rules([
spec01::first(self.order) == self.invoked,
spec01::unique(self.order),
spec01::contains(self.order, PagerControl.Size)
])]
struct PagerFocus {
    invoked: PagerControl;
    order: List<PagerControl>;
}

PagerFocus pagerFromNext {
    invoked: PagerControl.Next;
    order: [PagerControl.Next, PagerControl.Previous, PagerControl.Size];
}

PagerFocus pagerFromPrevious {
    invoked: PagerControl.Previous;
    order: [PagerControl.Previous, PagerControl.Next, PagerControl.Size];
}

PagerFocus pagerFromSize {
    invoked: PagerControl.Size;
    order: [PagerControl.Size];
}

// Where a part of a row lives: a row editor, a toggle or an upload keeps its
// native interaction; only secondary commands belong in a menu.
#[seq(53)]
enum RowPart { Primary, Secondary, Field }

// How many filter positions stay outside the disclosure: a filter group
// takes one position even when several of its fields are bound; search,
// pinned fields and reset stay outside it.
#[seq(54)]
#[rules([
self.keep <= self.limit
])]
struct FilterLayout {
    limit: Natural;
    keep: Natural;
}

// The finite control decisions projected once (0.6.x DisclosurePolicy): the
// widest compact display, the compact and wide filter bars, and which row
// parts live in a menu. Its tables `edge`, `inside` and `changes` are the
// transitions of Menu and Panel.
#[seq(55)]
struct DisclosurePolicy {
    compact_max_width: Natural;
    compact: FilterLayout;
    wide: FilterLayout;
    menu: Map<RowPart, Bool>;
}

FilterLayout compactFilters {
    limit: 0;
    keep: 0;
}

FilterLayout wideFilters {
    limit: 4;
    keep: 3;
}

DisclosurePolicy disclosure {
    compact_max_width: 600;
    compact: compactFilters;
    wide: wideFilters;
    menu: {[RowPart.Primary]: false, [RowPart.Secondary]: true, [RowPart.Field]: false};
}
