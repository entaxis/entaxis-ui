spec 0.3

package ui::kit;

use ui;

// A link to a page of the site, an anchor of a page or a file the build ships beside the pages; its text is its name.
Component kitTextLink {
    symbol: "TextLink";
    parameters: [kitTextLink_p_id, kitTextLink_p_href];
    slots: [kitTextLink_s_children];
    body: kitTextLink_n0;
}

Parameter kitTextLink_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitTextLink_p_href {
    name: "href";
    valueType: "Text";
}

SlotDecl kitTextLink_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitTextLink_n0 {
    form: ui::BodyForm.Element;
    element: kitTextLink_n0_el;
}

Element kitTextLink_n0_el {
    id: "n0";
    kind: ui::ElementKind.Link;
    anchor: kitTextLink_n0_id;
    text: kitTextLink_n0_runs;
    destination: kitTextLink_n0_destination;
    appearance: kitTextLink_n0_app;
    semantics: kitTextLink_n0_sem;
}

Binding kitTextLink_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitTextLink_n0_runs {
    runs: [kitTextLink_n0_r0];
}

Run kitTextLink_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitTextLink_n0_r0_slot;
}

SlotRef kitTextLink_n0_r0_slot {
    name: "children";
}

Destination kitTextLink_n0_destination {
    href: kitTextLink_n0_href;
}

TextRuns kitTextLink_n0_href {
    runs: [kitTextLink_n0_href_r0];
}

Run kitTextLink_n0_href_r0 {
    form: ui::RunForm.Binding;
    binding: kitTextLink_n0_href_r0_v;
}

Binding kitTextLink_n0_href_r0_v {
    expression: "href";
    dependencies: ["href"];
}

Appearance kitTextLink_n0_app {
    variant: kitTextLink_n0_variant;
}

TextRuns kitTextLink_n0_variant {
    runs: [kitTextLink_n0_variant_r0];
}

Run kitTextLink_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-text-link";
}

Semantics kitTextLink_n0_sem {
    role: ui::Role.Link;
}
