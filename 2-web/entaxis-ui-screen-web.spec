/// Publish a local, finite preview without the application state, command inputs or handler source.
package entaxis-ui-screen-web;
use entaxis-ui-compose, entaxis-ui-document, html;

/// Refuse an incomplete graph or a target that cannot render the whole document.
fn screen_html(title: String, playback: entaxis-ui-compose::Playback) -> String {
    let screen = playback.screen;
    if playback.code != "" || screen == null || !document_supported(screen.tree)
        || len(playback.frames) == 0
        || !contains(range(len(playback.frames)), playback.first) {
        ""
    } else {
        let controls = from_entries(map(screen.sites, |s| [s.key, s.control]));
        let data = to_json(
            {controls: controls, playback: {first: playback.first, frames: playback.frames}},
        );
        SimulationPage(title, screen, data)
    }
}

/// All dynamic data, including the graph, passes through the HTML printer.
component SimulationPage(title: String, screen: entaxis-ui-compose::Screen, data: String) {
    <doctype />
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>{title}</title>
        <link rel="stylesheet" href="theme.css" />
        <script src="simulation.js" defer="true" />
      </head>
      <body>
        <main data-preview={data}>
          <DocumentNode n={screen.tree} />
        </main>
      </body>
    </html>
}

/// Only a local, deferred binding may run on this profile.
element script {
    attributes: {src: "url", defer: "bool"};
}
