// entaxis-ui-document/forms.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.


/// The initial DOM contains no field values, network destinations or enabled actions.
component FormControl(n: entaxis-ui::PageNode) {
    <If test={n.control == "Form"}>
      <form id={n.id} aria-label={n.label} class="Column kit-form">
        <Each of={default(n.children, [])} as="child">
          <DocumentNode n={child} />
        </Each>
      </form>
    </If>
    <If test={n.control == "TextField"}>
      <div class="kit-field">
        <label for={n.id}>{n.label}</label>
        <input id={n.id} type="text" aria-describedby={n.id + "-hint"} required="true" disabled="true" />
        <p id={n.id + "-hint"}>{n.text}</p>
      </div>
    </If>
    <If test={n.control == "Checkbox"}>
      <label class="kit-checkbox" for={n.id}>
        <input id={n.id} type="checkbox" disabled="true" />
        {n.text}
      </label>
    </If>
    <If test={n.control == "SubmitButton"}>
      <button id={n.id} type="submit" class="kit-submit" disabled="true">{n.text}</button>
    </If>
    <If test={n.control == "ActionButton"}>
      <button id={n.id} type="button" class="kit-action" disabled="true">{n.text}</button>
    </If>
    <If test={n.control == "AccessNotice"}>
      <p id={n.id} role="status" class="kit-notice">{n.text}</p>
    </If>
}
