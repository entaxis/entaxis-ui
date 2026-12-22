spec 0.3

package ui::kit;

use ui;

// A choice of one value of a facet of the rows of the Filtered it stands in; its children are FilterOption components, the first one chosen until the person chooses.
Component kitFilter {
    symbol: "Filter";
    parameters: [kitFilter_p_id, kitFilter_p_label, kitFilter_p_facet];
    slots: [kitFilter_s_children];
    body: kitFilter_n0;
}

Parameter kitFilter_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitFilter_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitFilter_p_facet {
    name: "facet";
    valueType: "Text";
}

SlotDecl kitFilter_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitFilter_n0 {
    form: ui::BodyForm.Element;
    element: kitFilter_n0_el;
}

Element kitFilter_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitFilter_n0_id;
    facet: kitFilter_n0_facet;
    appearance: kitFilter_n0_app;
    semantics: kitFilter_n0_sem;
    children: [kitFilter_n1];
}

Binding kitFilter_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitFilter_n0_facet {
    runs: [kitFilter_n0_facet_r0];
}

Run kitFilter_n0_facet_r0 {
    form: ui::RunForm.Binding;
    binding: kitFilter_n0_facet_r0_v;
}

Binding kitFilter_n0_facet_r0_v {
    expression: "facet";
    dependencies: ["facet"];
}

Appearance kitFilter_n0_app {
    variant: kitFilter_n0_variant;
}

TextRuns kitFilter_n0_variant {
    runs: [kitFilter_n0_variant_r0];
}

Run kitFilter_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-filter";
}

Semantics kitFilter_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Filter;
    label: kitFilter_n0_label;
}

TextRuns kitFilter_n0_label {
    runs: [kitFilter_n0_label_r0];
}

Run kitFilter_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitFilter_n0_label_r0_v;
}

Binding kitFilter_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitFilter_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitFilter_n1_slot;
}

SlotRef kitFilter_n1_slot {
    name: "children";
}
