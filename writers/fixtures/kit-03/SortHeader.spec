spec 0.3

package ui::kit;

use ui;

// A TableHeader by whose column the reader sorts the rows of its DataTable, a button. The first press puts the largest number or the latest time first, or the texts from A to Z; the second one turns that round, and the third one gives the order of the data. A row without a value stays last.
Component kitSortHeader {
    symbol: "SortHeader";
    parameters: [kitSortHeader_p_id];
    slots: [kitSortHeader_s_children];
    body: kitSortHeader_n0;
}

Parameter kitSortHeader_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitSortHeader_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitSortHeader_n0 {
    form: ui::BodyForm.Element;
    element: kitSortHeader_n0_el;
}

Element kitSortHeader_n0_el {
    id: "n0";
    kind: ui::ElementKind.HeaderCell;
    anchor: kitSortHeader_n0_id;
    text: kitSortHeader_n0_runs;
    sorts: true;
}

Binding kitSortHeader_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitSortHeader_n0_runs {
    runs: [kitSortHeader_n0_r0];
}

Run kitSortHeader_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitSortHeader_n0_r0_slot;
}

SlotRef kitSortHeader_n0_r0_slot {
    name: "children";
}
