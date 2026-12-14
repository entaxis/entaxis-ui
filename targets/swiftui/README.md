# Entaxis Tutorial for macOS

The [Entaxis emitter](entaxis-ui-swiftui.spec) builds a Swift package with a macOS 14 deployment target. It takes the projected chapter and a registry keyed by chapter ID. A missing destination produces UI202 and no files. The payload includes the actual chapter and its library excerpt. It enters Swift through base64-encoded JSON. Templates live in [the package parts](entaxis-ui-swiftui/).

The root build checks the inputs and regenerates the sources on Linux. Native compilation, execution and accessibility inspection remain pending. Testing the macOS command alone does not exercise the generated SwiftUI application.

## Public verification procedure

Transfer the generated package from a verified build to a Mac with Swift 5.9 or later. Compare its four source digests to the [manifest](../../records/chapter/manifest.json) before testing. In the generated package run `swift test`. Record the actual SDK, OS, compiler, hardware scale, locale and fonts.

The three XCTest cases check the ordered chapter fields and action, a dropped acknowledgement followed by a failed receipt read, and a second reader activating a stale offer. The actor in these tests supplies deterministic transport outcomes. The real host still needs a native integration run.

Launch `swift run EntaxisTutorial` with `LIBRARY_URL` and `LIBRARY_BEARER` in the session environment. Use the loopback [LibraryHost](../../examples/library/entaxis-ui-library.spec) or an approved HTTPS service and a fresh reader token for that issuer. Supply the token without the Bearer prefix. Keep credentials out of evidence. A failed refresh disables submission. An unresolved submission must reconcile its own request ID before another loan.

Verify keyboard and VoiceOver activation of the chapter, its title and four pieces of content, the registered destination and back navigation. Check larger text, RTL, light and dark, and window resizing for clipping and reachability. Compare semantic content, routes, enabled state and loan outcomes to the web records. Capture focus restoration, dismissal, refresh after connection loss and disposal while a request is live. Record differences as findings. Native typography, platform colors, scroll physics and back navigation follow SwiftUI conventions.
