part entaxis-ui-command;

/// Relative paths in a standalone Linux installation. A source build also needs the toolchain at
/// build time. The installed command resolves its own neighbours.
struct Distribution {
    launcher: String,
    companion: String,
    release: List<String>,
}

/// Only a starter needs the built-in page assembler. The application cannot contribute paths under
/// the embedded SDK root.
fn project_sources(starter: Bool) -> List<String> {
    let common = ["0-spec", "1-kit", "2-web", "targets/web", "3-web/entaxis-ui-publication.spec"];
    if starter { common + ["3-web/starter"] } else { common }
}

/// The CLI and native companion are one pair. Only three standard library sources are needed
/// alongside the engines and their notices.
fn distribution() -> Distribution {
    {
        launcher: "bin/entaxis-ui",
        companion: "bin/entaxis-ui-host",
        release: [
            "bin/entaxis-systems",
            "bin/entaxis-realize",
            "systems/specs/std/html.spec",
            "systems/specs/pillars/information.spec",
            "systems/specs/pillars/logic.spec",
            "LICENSE",
            "THIRD-PARTY-NOTICES",
        ],
    }
}

/// The same inputs stage a fresh local installation and describe the minimum package.
query installation {
    package entaxis-ui-command
    | answer distribution()
}
