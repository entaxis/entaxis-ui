spec 0.3

package ui::kit;

use ui;

// A heading of the given level, 1 to 6; a document's title is 1, a section one deeper than the section that holds it.
Component kitSectionHeading {
    symbol: "SectionHeading";
    parameters: [kitSectionHeading_p_id, kitSectionHeading_p_level];
    slots: [kitSectionHeading_s_children];
    body: kitSectionHeading_n0;
}

Parameter kitSectionHeading_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitSectionHeading_p_level {
    name: "level";
    valueType: "Natural";
}

SlotDecl kitSectionHeading_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitSectionHeading_n0 {
    form: ui::BodyForm.Element;
    element: kitSectionHeading_n0_el;
}

Element kitSectionHeading_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitSectionHeading_n0_id;
    text: kitSectionHeading_n0_runs;
    semantics: kitSectionHeading_n0_sem;
}

Binding kitSectionHeading_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitSectionHeading_n0_runs {
    runs: [kitSectionHeading_n0_r0];
}

Run kitSectionHeading_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitSectionHeading_n0_r0_slot;
}

SlotRef kitSectionHeading_n0_r0_slot {
    name: "children";
}

Semantics kitSectionHeading_n0_sem {
    role: ui::Role.Heading;
    level: kitSectionHeading_n0_level;
}

Binding kitSectionHeading_n0_level {
    expression: "level";
    dependencies: ["level"];
}
