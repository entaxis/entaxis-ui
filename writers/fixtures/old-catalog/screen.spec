spec 0.3

package desk;

use ui;

// The page of gaps: the old page over the values of the unit desk.spec.
Page gapsFile {
    file: "gaps.html";
    title: "Gaps · Field Notes";
    language: "en";
    entry: gapsScreen;
    arguments: [gapsFile_desk];
}

Argument gapsFile_desk {
    parameter: "desk";
    form: ui::ArgumentForm.Record;
    record: "desk::gapsDesk";
}

Component gapsScreen {
    symbol: "GapsScreen";
    parameters: [gapsScreen_desk];
    body: gapsScreen_n0;
}

Parameter gapsScreen_desk {
    name: "desk";
    valueType: "desk::GapsDesk";
}

Body gapsScreen_n0 {
    form: ui::BodyForm.Call;
    call: gapsScreen_n0_call;
}

Call gapsScreen_n0_call {
    component: grvGapsPage;
    arguments: [gapsScreen_n0_view];
}

Argument gapsScreen_n0_view {
    parameter: "view";
    form: ui::ArgumentForm.Binding;
    value: gapsScreen_n0_value;
}

Binding gapsScreen_n0_value {
    expression: "desk.view";
    dependencies: ["desk"];
}
