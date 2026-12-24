spec 0.3

package ui::kit;

use ui;

// The past of a Kpi as a quiet line behind its number, drawn of points in time with a number each; a point without a value is a gap. Its text for a reader without the line is pastMessage, filled with the first, last, lowest and highest value; without a value there is no line and no text.
Component kitKpiLine {
    symbol: "KpiLine";
    parameters: [kitKpiLine_p_id, kitKpiLine_p_points, kitKpiLine_p_pastMessage];
    body: kitKpiLine_n0;
}

Parameter kitKpiLine_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitKpiLine_p_points {
    name: "points";
    valueType: "List<ui::Point>";
}

Parameter kitKpiLine_p_pastMessage {
    name: "pastMessage";
    valueType: "Text";
    default: "First {first}, last {last}, lowest {lowest}, highest {highest}";
}

Body kitKpiLine_n0 {
    form: ui::BodyForm.Element;
    element: kitKpiLine_n0_el;
}

Element kitKpiLine_n0_el {
    id: "n0";
    kind: ui::ElementKind.Line;
    anchor: kitKpiLine_n0_id;
    points: kitKpiLine_n0_points;
    appearance: kitKpiLine_n0_app;
    semantics: kitKpiLine_n0_sem;
}

Binding kitKpiLine_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Binding kitKpiLine_n0_points {
    expression: "points";
    dependencies: ["points"];
}

Appearance kitKpiLine_n0_app {
    variant: kitKpiLine_n0_variant;
}

TextRuns kitKpiLine_n0_variant {
    runs: [kitKpiLine_n0_variant_r0];
}

Run kitKpiLine_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-kpi-line";
}

Semantics kitKpiLine_n0_sem {
    messages: [kitKpiLine_n0_pastMessage];
}

MessageText kitKpiLine_n0_pastMessage {
    code: "past";
    text: kitKpiLine_n0_pastMessage_text;
}

TextRuns kitKpiLine_n0_pastMessage_text {
    runs: [kitKpiLine_n0_pastMessage_text_r0];
}

Run kitKpiLine_n0_pastMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitKpiLine_n0_pastMessage_text_r0_v;
}

Binding kitKpiLine_n0_pastMessage_text_r0_v {
    expression: "pastMessage";
    dependencies: ["pastMessage"];
}
