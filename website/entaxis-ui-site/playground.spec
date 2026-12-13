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
component Playground() {
    <div id="interactive">
      <noscript>
        <p>Enable JavaScript to run the editor, or build this file with the command in Get started.</p>
        <CodeBlock id="offline-example" filename="index.spec" language="Entaxis JSX" source={spec_source("app").text} />
      </noscript>
      <div id="studio" hidden="true">
        <div class="lab-controls">
          <label for="project">Example</label>
          <select id="project">
            <option value="hello">Greeting</option>
            <option value="reading">Reading list</option>
            <option value="command">Code block</option>
          </select>
          <button type="button" id="reset">Reset</button>
          <button type="button" id="download">Save file</button>
          <button type="button" id="run">Run</button>
        </div>
        <div class="lab-panes">
          <div class="lab-input">
            <fieldset class="lab-tabs">
              <legend>Source file</legend>
              <input type="radio" name="file" id="index" checked="true" />
              <label for="index">index.spec</label>
              <input type="radio" name="file" id="theme" />
              <label for="theme">theme.spec</label>
            </fieldset>
            <div class="edit-area">
              <pre class="code" id="tokens" aria-hidden="true" />
              <textarea id="editor" aria-label="Edit index.spec" rows="16" />
            </div>
          </div>
          <div class="lab-output">
            <fieldset class="lab-tabs">
              <legend>Output</legend>
              <input type="radio" name="result" id="preview" checked="true" />
              <label for="preview">Preview</label>
              <input type="radio" name="result" id="html-code" />
              <label for="html-code">HTML</label>
              <input type="radio" name="result" id="tree" />
              <label for="tree">Page tree</label>
            </fieldset>
            <div class="lab-views">
              <div id="preview-mount" />
              <pre id="markup" tabindex="0" aria-label="Compiled HTML" />
              <pre id="json" tabindex="0" aria-label="Page tree JSON" />
            </div>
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
      </div>
    </div>
}

/// Load scripts only on the playground page.
element script {
    attributes: {src: "url", defer: "bool"};
}
