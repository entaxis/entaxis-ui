/// Browser phone presentation. The application supplies the private lease at run time. A control
/// exists only in phases that can carry out its action.
package entaxis-ui-phone;

/// View states observed by the browser host.
enum PhonePhase { offline, registering, ready, incoming, preparing, dialling, ringing, answering,
    connected, ending }

/// Human actions, independent of the SIP transaction or media engine.
enum PhoneAction { connect, disconnect, dial, answer, reject, hangup, mute, resume }

/// The same controls retain focus across phase and microphone changes.
struct PhoneControl {
    id: PhoneAction,
    label: String,
    phases: List<PhonePhase>,
}

/// All labels, visibility and dialling choices come from this projection. No address, credential or
/// account-specific name belongs here.
struct PhoneView {
    title: String,
    directory: String,
    empty: String,
    states: Map<String, String>,
    controls: List<PhoneControl>,
    problems: Map<String, String>,
}

/// Labels and permissions for the single-call profile.
fn phone_view() -> PhoneView {
    {
        title: "Phone",
        directory: "Destination",
        empty: "No destinations available",
        states: {
            offline: "Offline",
            registering: "Connecting…",
            ready: "Ready",
            incoming: "Incoming call",
            preparing: "Opening microphone…",
            dialling: "Calling…",
            ringing: "Ringing…",
            answering: "Answering…",
            connected: "Connected",
            ending: "Ending call…",
        },
        controls: [
            {id: "connect", label: "Connect", phases: ["offline"]},
            {id: "dial", label: "Call", phases: ["ready"]},
            {id: "answer", label: "Answer", phases: ["incoming"]},
            {id: "reject", label: "Decline", phases: ["incoming"]},
            {id: "mute", label: "Mute", phases: ["connected"]},
            {id: "resume", label: "Play audio", phases: ["connected"]},
            {
                id: "hangup",
                label: "Hang up",
                phases: ["preparing", "dialling", "ringing", "answering", "connected"],
            },
            {id: "disconnect", label: "Disconnect", phases: ["ready", "registering"]},
        ],
        problems: {
            access: "Phone access unavailable. Sign in again.",
            registration: "Registration failed. Reconnect to retry.",
            microphone: "Microphone unavailable. Check your browser permissions.",
            refused: "Call declined or unavailable.",
            media: "Audio unavailable. Check your network.",
            playback: "Choose Play audio to hear this call.",
            ended: "Call ended.",
            connection: "Connection lost. Reconnect to retry.",
        },
    }
}

/// A host applies availability before handling a click and hides the playback retry until needed.
fn phone_actions(phase: PhonePhase, blocked: Bool) -> List<PhoneAction> {
    pluck(
        filter(
            phone_view().controls,
            |c| contains(c.phases, phase) && (c.id != "resume" || blocked),
        ),
        "id",
    )
}

examples phone_actions {
    case("offline", false) => ["connect"];
    case("registering", false) => ["disconnect"];
    case("ready", false) => ["dial", "disconnect"];
    case("incoming", false) => ["answer", "reject"];
    case("preparing", false) => ["hangup"];
    case("dialling", false) => ["hangup"];
    case("ringing", false) => ["hangup"];
    case("answering", false) => ["hangup"];
    case("connected", false) => ["mute", "hangup"];
    case("connected", true) => ["mute", "resume", "hangup"];
    case("ending", true) => [];
}
