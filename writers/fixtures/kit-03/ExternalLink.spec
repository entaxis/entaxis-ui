spec 0.3

package ui::kit;

use ui;

// A link to an address outside the site, an absolute http or https URL; its text is its name.
Component kitExternalLink {
    symbol: "ExternalLink";
    parameters: [kitExternalLink_p_id, kitExternalLink_p_address];
    slots: [kitExternalLink_s_children];
    body: kitExternalLink_n0;
}

Parameter kitExternalLink_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitExternalLink_p_address {
    name: "address";
    valueType: "Text";
}

SlotDecl kitExternalLink_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitExternalLink_n0 {
    form: ui::BodyForm.Element;
    element: kitExternalLink_n0_el;
}

Element kitExternalLink_n0_el {
    id: "n0";
    kind: ui::ElementKind.Link;
    anchor: kitExternalLink_n0_id;
    text: kitExternalLink_n0_runs;
    destination: kitExternalLink_n0_destination;
    appearance: kitExternalLink_n0_app;
    semantics: kitExternalLink_n0_sem;
}

Binding kitExternalLink_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitExternalLink_n0_runs {
    runs: [kitExternalLink_n0_r0];
}

Run kitExternalLink_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitExternalLink_n0_r0_slot;
}

SlotRef kitExternalLink_n0_r0_slot {
    name: "children";
}

Destination kitExternalLink_n0_destination {
    external: kitExternalLink_n0_external;
}

TextRuns kitExternalLink_n0_external {
    runs: [kitExternalLink_n0_external_r0];
}

Run kitExternalLink_n0_external_r0 {
    form: ui::RunForm.Binding;
    binding: kitExternalLink_n0_external_r0_v;
}

Binding kitExternalLink_n0_external_r0_v {
    expression: "address";
    dependencies: ["address"];
}

Appearance kitExternalLink_n0_app {
    variant: kitExternalLink_n0_variant;
}

TextRuns kitExternalLink_n0_variant {
    runs: [kitExternalLink_n0_variant_r0];
}

Run kitExternalLink_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-text-link";
}

Semantics kitExternalLink_n0_sem {
    role: ui::Role.Link;
}
