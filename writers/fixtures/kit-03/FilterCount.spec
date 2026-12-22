spec 0.3

package ui::kit;

use ui;

// How many of the rows of a Filtered show, by shownMessage, which names both numbers; its text is what the page says while no script runs, when every row shows.
Component kitFilterCount {
    symbol: "FilterCount";
    parameters: [kitFilterCount_p_id, kitFilterCount_p_shownMessage];
    slots: [kitFilterCount_s_children];
    body: kitFilterCount_n0;
}

Parameter kitFilterCount_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitFilterCount_p_shownMessage {
    name: "shownMessage";
    valueType: "Text";
    default: "{shown} of {total}";
}

SlotDecl kitFilterCount_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitFilterCount_n0 {
    form: ui::BodyForm.Element;
    element: kitFilterCount_n0_el;
}

Element kitFilterCount_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitFilterCount_n0_id;
    text: kitFilterCount_n0_runs;
    appearance: kitFilterCount_n0_app;
    semantics: kitFilterCount_n0_sem;
}

Binding kitFilterCount_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitFilterCount_n0_runs {
    runs: [kitFilterCount_n0_r0];
}

Run kitFilterCount_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitFilterCount_n0_r0_slot;
}

SlotRef kitFilterCount_n0_r0_slot {
    name: "children";
}

Appearance kitFilterCount_n0_app {
    variant: kitFilterCount_n0_variant;
}

TextRuns kitFilterCount_n0_variant {
    runs: [kitFilterCount_n0_variant_r0];
}

Run kitFilterCount_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-filter-count";
}

Semantics kitFilterCount_n0_sem {
    role: ui::Role.Status;
    control: ui::Control.FilterCount;
    messages: [kitFilterCount_n0_shownMessage];
}

MessageText kitFilterCount_n0_shownMessage {
    code: "shown";
    text: kitFilterCount_n0_shownMessage_text;
}

TextRuns kitFilterCount_n0_shownMessage_text {
    runs: [kitFilterCount_n0_shownMessage_text_r0];
}

Run kitFilterCount_n0_shownMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitFilterCount_n0_shownMessage_text_r0_v;
}

Binding kitFilterCount_n0_shownMessage_text_r0_v {
    expression: "shownMessage";
    dependencies: ["shownMessage"];
}
