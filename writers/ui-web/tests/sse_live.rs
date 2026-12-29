//! The generated ui-web runtime's live updates: a served API exposing GET /_events (SSE) refreshes
//! the page on each committed event without a polling timer, and the timer is only the fallback
//! when SSE is unavailable or not configured.
use ui_web::RUNTIME;

/// The generated app.js wires EventSource('/_events'), refreshes on committed messages, and sets a
/// polling timer only while the live source is not connected.
#[test]
fn runtime_sse_updates_without_polling() {
    assert!(
        RUNTIME.contains("new EventSource('/_events')"),
        "the generated JS wires EventSource('/_events')"
    );
    assert!(
        RUNTIME.contains("source.addEventListener(\"message\""),
        "the generated JS listens for committed SSE events"
    );
    assert!(
        RUNTIME.contains("for (const watch of [...watchers]) watch.refresh()"),
        "a committed event refreshes the page's queries immediately"
    );
    assert!(
        RUNTIME.contains("if (started && every !== null && !liveUpdates.active)"),
        "the polling timer is set only when the SSE source is not connected"
    );
    assert!(
        RUNTIME.contains("source.addEventListener(\"error\", () => connected(false))"),
        "SSE failure falls back to timer polling"
    );
}
