spec 0.3

package ui::kit;

use ui;

// When something happened, by the clock of its reader, with the date unless it was today; at is milliseconds since 1970 in UTC. Without an at it is empty.
Component kitClockTime {
    symbol: "ClockTime";
    parameters: [kitClockTime_p_id, kitClockTime_p_at];
    body: kitClockTime_n0;
}

Parameter kitClockTime_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitClockTime_p_at {
    name: "at";
    valueType: "Option<Natural>";
}

Body kitClockTime_n0 {
    form: ui::BodyForm.Element;
    element: kitClockTime_n0_el;
}

Element kitClockTime_n0_el {
    id: "n0";
    kind: ui::ElementKind.Time;
    anchor: kitClockTime_n0_id;
    at: kitClockTime_n0_at;
    appearance: kitClockTime_n0_app;
}

Binding kitClockTime_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Binding kitClockTime_n0_at {
    expression: "at";
    dependencies: ["at"];
}

Appearance kitClockTime_n0_app {
    variant: kitClockTime_n0_variant;
}

TextRuns kitClockTime_n0_variant {
    runs: [kitClockTime_n0_variant_r0];
}

Run kitClockTime_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-clock-time";
}
