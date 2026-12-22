spec 0.3

package ui::kit;

use ui;

// The brand of a page in its PageHeader, its name beside its mark and the page's heading of level 1; a branding overlay's brand fills it with its own name and logo.
Component kitBrand {
    symbol: "Brand";
    parameters: [kitBrand_p_id];
    slots: [kitBrand_s_children];
    body: kitBrand_n0;
}

Parameter kitBrand_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitBrand_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitBrand_n0 {
    form: ui::BodyForm.Element;
    element: kitBrand_n0_el;
}

Element kitBrand_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitBrand_n0_id;
    text: kitBrand_n0_runs;
    appearance: kitBrand_n0_app;
    semantics: kitBrand_n0_sem;
}

Binding kitBrand_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitBrand_n0_runs {
    runs: [kitBrand_n0_r0];
}

Run kitBrand_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitBrand_n0_r0_slot;
}

SlotRef kitBrand_n0_r0_slot {
    name: "children";
}

Appearance kitBrand_n0_app {
    variant: kitBrand_n0_variant;
}

TextRuns kitBrand_n0_variant {
    runs: [kitBrand_n0_variant_r0];
}

Run kitBrand_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-brand";
}

Semantics kitBrand_n0_sem {
    role: ui::Role.Brand;
}
