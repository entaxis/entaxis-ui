// entaxis-ui-document/tabs.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.


/// Native radio groups support arrow keys without scripts. An editor may share one native text area
/// across files and handle the selected ID itself.
component TabStrip(n: entaxis-ui::PageNode, panels: Bool) {
    <fieldset id={n.id} class="kit-tabs">
      <legend>{n.label}</legend>
      <Each of={range(len(n.children))} as="i">
        <input type="radio" name={n.id} id={n.children[i].id} checked={i == 0} />
        <label for={n.children[i].id}>{n.children[i].label}</label>
        <If test={panels}>
          <div class="kit-panel">
            <Each of={n.children[i].children} as="child">
              <DocumentNode n={child} />
            </Each>
          </div>
        </If>
      </Each>
    </fieldset>
}

/// Native HTML elements group mutually exclusive choices.
element fieldset {
    extends: "global";
}

/// A fieldset's accessible name.
element legend {
    extends: "global";
}
