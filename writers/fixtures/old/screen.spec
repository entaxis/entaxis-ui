spec 0.3

package shelf;

use ui;

// The page of the shelf: the old page over the values of the unit page.spec.
Page shelfFile {
    file: "shelf.html";
    title: "Shelf - The lending shelf";
    language: "en";
    entry: shelfScreen;
    arguments: [shelfFile_desk];
}

Argument shelfFile_desk {
    parameter: "desk";
    form: ui::ArgumentForm.Record;
    record: "shelf::shelfDesk";
}

Component shelfScreen {
    symbol: "ShelfScreen";
    parameters: [shelfScreen_desk];
    body: shelfScreen_n0;
}

Parameter shelfScreen_desk {
    name: "desk";
    valueType: "shelf::ShelfDesk";
}

Body shelfScreen_n0 {
    form: ui::BodyForm.Call;
    call: shelfScreen_n0_call;
}

Call shelfScreen_n0_call {
    component: shelfPage;
    arguments: [shelfScreen_n0_view];
}

Argument shelfScreen_n0_view {
    parameter: "view";
    form: ui::ArgumentForm.Binding;
    value: shelfScreen_n0_value;
}

Binding shelfScreen_n0_value {
    expression: "desk.view";
    dependencies: ["desk"];
}
