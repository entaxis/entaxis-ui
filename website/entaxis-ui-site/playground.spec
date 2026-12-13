part entaxis-ui-site;

/// A precomputed HTML view of the same sample can be shown as escaped code.
fn site_html(root: entaxis-ui::PageNode) -> String {
    replace(WebNode(root, [], ""), "><", ">\n<")
}

/// The displayed source round trips to the loaded declaration.
component CodeView(source: String) {
    <pre class="code">
      <code>
        <Each of={site_tokens(source)} as="token">
          <span class={token.style}>{token.text}</span>
        </Each>
      </code>
    </pre>
}

/// Controls switch between prebuilt projections. They do not execute code in the browser.
component Playground(samples: List<Sample>) {
    <div class="workbench">
      <fieldset class="choices">
        <legend>Example</legend>
        <input id="greeting" type="radio" name="example" checked="true" />
        <label for="greeting">{samples[0].title}</label>
        <input id="collection" type="radio" name="example" />
        <label for="collection">{samples[1].title}</label>
        <input id="condition" type="radio" name="example" />
        <label for="condition">{samples[2].title}</label>
      </fieldset>
      <div class="workspace">
        <div class="editor">
          <div class="file">
            <span class="file-symbol" aria-hidden="true">{"</>"}</span>
            Example.spec
            <span>JSX</span>
          </div>
          <Each of={samples} as="sample">
            <div class={"sample " + sample.name}>
              <CodeView source={sample.source} />
              <div class="props">
                <span>Inputs</span>
                <code>{sample.props}</code>
              </div>
            </div>
          </Each>
        </div>
        <div class="result">
          <fieldset class="modes">
            <legend>Output</legend>
            <input type="radio" id="preview" name="output" checked="true" />
            <label for="preview">Preview</label>
            <input type="radio" id="tree" name="output" />
            <label for="tree">Page tree</label>
            <input type="radio" id="html-code" name="output" />
            <label for="html-code">HTML</label>
          </fieldset>
          <Each of={samples} as="sample">
            <div class={"sample " + sample.name}>
              <div class="render">
                <WebNode n={sample.root} samples={[]} source="" />
              </div>
              <pre class="tree">
                <code>{str(sample.root)}</code>
              </pre>
              <pre class="markup">
                <code>{site_html(sample.root)}</code>
              </pre>
            </div>
          </Each>
        </div>
      </div>
    </div>
}
