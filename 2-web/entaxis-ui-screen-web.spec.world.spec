// entaxis-ui-screen-web.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-screen-web;
use entaxis-ui-compose, entaxis-ui-document, html;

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
