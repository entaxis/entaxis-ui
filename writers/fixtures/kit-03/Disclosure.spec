spec 0.3

package ui::kit;

use ui;

// A section closed at first, or open with opened true, which the person opens and closes by its label; its children show while it is open. accessibleName, when given, names it apart from the label it shows, beginning with that label, such as a message of the row that tells the disclosures of a list apart. available, when true, says its action is available, as an Available note it holds does; in an ActionRow a closed Disclosure that is available by neither is hidden, and the first available one is the row's primary action. Left out or false, available leaves it to the notes.
Component kitDisclosure {
    symbol: "Disclosure";
    parameters: [kitDisclosure_p_id, kitDisclosure_p_label, kitDisclosure_p_accessibleName, kitDisclosure_p_available, kitDisclosure_p_opened];
    slots: [kitDisclosure_s_children];
    body: kitDisclosure_n0;
}

Parameter kitDisclosure_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitDisclosure_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitDisclosure_p_accessibleName {
    name: "accessibleName";
    valueType: "Option<Text>";
}

Parameter kitDisclosure_p_available {
    name: "available";
    valueType: "Option<Bool>";
}

Parameter kitDisclosure_p_opened {
    name: "opened";
    valueType: "Option<Bool>";
}

SlotDecl kitDisclosure_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitDisclosure_n0 {
    form: ui::BodyForm.Element;
    element: kitDisclosure_n0_el;
}

Element kitDisclosure_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitDisclosure_n0_id;
    available: kitDisclosure_n0_available;
    opened: kitDisclosure_n0_opened;
    appearance: kitDisclosure_n0_app;
    semantics: kitDisclosure_n0_sem;
    children: [kitDisclosure_n1];
}

Binding kitDisclosure_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Binding kitDisclosure_n0_available {
    expression: "available";
    dependencies: ["available"];
}

Binding kitDisclosure_n0_opened {
    expression: "opened";
    dependencies: ["opened"];
}

Appearance kitDisclosure_n0_app {
    variant: kitDisclosure_n0_variant;
}

TextRuns kitDisclosure_n0_variant {
    runs: [kitDisclosure_n0_variant_r0];
}

Run kitDisclosure_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-disclosure";
}

Semantics kitDisclosure_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Disclosure;
    label: kitDisclosure_n0_label;
    accessibleName: kitDisclosure_n0_accessibleName;
}

TextRuns kitDisclosure_n0_label {
    runs: [kitDisclosure_n0_label_r0];
}

Run kitDisclosure_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitDisclosure_n0_label_r0_v;
}

Binding kitDisclosure_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

TextRuns kitDisclosure_n0_accessibleName {
    runs: [kitDisclosure_n0_accessibleName_r0];
}

Run kitDisclosure_n0_accessibleName_r0 {
    form: ui::RunForm.Binding;
    binding: kitDisclosure_n0_accessibleName_r0_v;
}

Binding kitDisclosure_n0_accessibleName_r0_v {
    expression: "accessibleName";
    dependencies: ["accessibleName"];
}

Body kitDisclosure_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitDisclosure_n1_slot;
}

SlotRef kitDisclosure_n1_slot {
    name: "children";
}
