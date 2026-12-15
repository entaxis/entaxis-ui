part entaxis-ui-site;

/// Reuse the kit declarations from this website. The editor always receives a complete project.
fn editable_example(name: String) -> String {
    let source = site_source(spec_source("entaxis-ui-samples").text, name);
    "/// My page.\npackage app;\nuse entaxis-ui-jsx, entaxis-ui-kit;\n\n/// The page starts \
        here.\n"
        + replace(source, "component " + name + "(", "component Index(")
        + "\n"
}

/// The host moves text between native controls and the local Entaxis worker.
component Playground(n: entaxis-ui::PageNode) {
    <div id={n.id}>
      <noscript>
        <p>Enable JavaScript to run the editor, or build this file with the command in Get started.</p>
        <CodeBlock id="offline-example" filename="index.spec" language="Entaxis JSX" source={spec_source("app").text} />
      </noscript>
      <div id="studio" hidden="true">
        <div class="lab-panes">
          <div class="lab-controls lab-example">
            <label for="project">Example</label>
            <select id="project">
              <option value="hello">Greeting</option>
              <option value="reading">Reading list</option>
              <option value="command">Code block</option>
              <option value="tabs">Tabs</option>
              <option value="form">Form and access</option>
            </select>
          </div>
          <div class="lab-input">
            <TabStrip n={n.children[0]} panels={false} />
            <div class="edit-area">
              <pre class="code" id="tokens" data-ui-output="true" aria-hidden="true" />
              <textarea id="editor" aria-label="Edit index.spec" rows="16" />
            </div>
          </div>
          <div class="lab-controls lab-actions">
            <button type="button" id="reset" data-ui-action="reset" aria-controls="editor">Reset</button>
            <button type="button" id="download" data-ui-action="download" aria-controls="editor">Save file</button>
            <button type="button" id="run" data-ui-action="refresh" aria-controls="studio">Run</button>
          </div>
          <div class="lab-output">
            <DocumentNode n={n.children[1]} />
          </div>
        </div>
        <div class="lab-note">
          <p id="status" role="status">Loading Entaxis…</p>
          <p id="shortcut">Ctrl or ⌘ + Enter to run</p>
        </div>
        <pre id="diagnostic" role="alert" hidden="true" />
        <p class="lab-detail">Edits stay in this tab. Save the current file to keep your changes. Reset restores both files for this example.</p>
      </div>
      <div hidden="true">
        <pre id="hello-source">{spec_source("app").text}</pre>
        <pre id="reading-source">{editable_example("Reading")}</pre>
        <pre id="command-source">{editable_example("Command")}</pre>
        <pre id="tabs-source">{editable_example("Panels")}</pre>
        <pre id="form-source">{editable_example("Profile")}</pre>
      </div>
    </div>
}

/// Deferred local scripts for the two interactive pages.
element script {
    attributes: {src: "url", defer: "bool"};
}
