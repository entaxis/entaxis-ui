// entaxis-ui-code-web.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-code-web;
use html;

/// The displayed source round trips to the loaded declaration.
component CodeView(source: String, language: String) {
    <pre class="code">
      <code>
        <Each of={code_tokens(source, language)} as="token">
          <span class={token.style}>{token.text}</span>
        </Each>
      </code>
    </pre>
}

/// A labeled listing. The same renderer handles terminal commands and Entaxis source.
component CodeBlock(id: String, filename: String, language: String, source: String) {
    <div id={id} class="code-panel">
      <div class="code-heading">
        <span class="code-file">{filename}</span>
        <span class="code-lang">{language}</span>
      </div>
      <CodeView source={source} language={language} />
    </div>
}

/// Preformatted source code.
element pre {
    extends: "global";
}
