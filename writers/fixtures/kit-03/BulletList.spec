spec 0.3

package ui::kit;

use ui;

// An unordered list; each child is one item, marked by a bullet.
Component kitBulletList {
    symbol: "BulletList";
    parameters: [kitBulletList_p_id];
    slots: [kitBulletList_s_children];
    body: kitBulletList_n0;
}

Parameter kitBulletList_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitBulletList_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitBulletList_n0 {
    form: ui::BodyForm.Element;
    element: kitBulletList_n0_el;
}

Element kitBulletList_n0_el {
    id: "n0";
    kind: ui::ElementKind.UnorderedList;
    anchor: kitBulletList_n0_id;
    children: [kitBulletList_n1];
}

Binding kitBulletList_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Body kitBulletList_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitBulletList_n1_slot;
}

SlotRef kitBulletList_n1_slot {
    name: "children";
}
