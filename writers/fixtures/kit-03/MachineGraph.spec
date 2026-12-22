spec 0.3

package ui::kit;

use ui;

// A state machine's graph, its states as nodes and one edge per pair of states a transition joins, drawn where the layout library places them; the current state, the transitions enabled now, the one the last step took, those whose guard cannot be decided now and those whose guard stopped with an error are marked from data, and each mark may be left out, so a graph without marks shows the machine alone. Under the drawing a legend lists the marks a node or an edge carries. nodeMessage names a node by its id, initialMessage the initial node, edgeMessage an edge by its states and its labels, maybeMessage and failingMessage an edge whose guard is undecided or failed, the legend messages the legend's entries, and layoutMessage says why a graph known at run time alone is not drawn.
Component kitMachineGraph {
    symbol: "MachineGraph";
    parameters: [kitMachineGraph_p_id, kitMachineGraph_p_label, kitMachineGraph_p_graph, kitMachineGraph_p_current, kitMachineGraph_p_enabled, kitMachineGraph_p_taken, kitMachineGraph_p_maybe, kitMachineGraph_p_failing, kitMachineGraph_p_nodeMessage, kitMachineGraph_p_initialMessage, kitMachineGraph_p_edgeMessage, kitMachineGraph_p_maybeMessage, kitMachineGraph_p_failingMessage, kitMachineGraph_p_layoutMessage, kitMachineGraph_p_legendCurrentMessage, kitMachineGraph_p_legendEnabledMessage, kitMachineGraph_p_legendTakenMessage, kitMachineGraph_p_legendMaybeMessage, kitMachineGraph_p_legendFailingMessage];
    body: kitMachineGraph_n0;
}

Parameter kitMachineGraph_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitMachineGraph_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitMachineGraph_p_graph {
    name: "graph";
    valueType: "ui::StateGraph";
}

Parameter kitMachineGraph_p_current {
    name: "current";
    valueType: "Option<Text>";
}

Parameter kitMachineGraph_p_enabled {
    name: "enabled";
    valueType: "Option<List<Natural>>";
}

Parameter kitMachineGraph_p_taken {
    name: "taken";
    valueType: "Option<Natural>";
}

Parameter kitMachineGraph_p_maybe {
    name: "maybe";
    valueType: "Option<List<Natural>>";
}

Parameter kitMachineGraph_p_failing {
    name: "failing";
    valueType: "Option<List<Natural>>";
}

Parameter kitMachineGraph_p_nodeMessage {
    name: "nodeMessage";
    valueType: "Text";
    default: "{id}";
}

Parameter kitMachineGraph_p_initialMessage {
    name: "initialMessage";
    valueType: "Text";
    default: "{id}, initial";
}

Parameter kitMachineGraph_p_edgeMessage {
    name: "edgeMessage";
    valueType: "Text";
    default: "{from} to {to}: {labels}";
}

Parameter kitMachineGraph_p_maybeMessage {
    name: "maybeMessage";
    valueType: "Text";
    default: "{from} to {to}: {labels}, may be enabled";
}

Parameter kitMachineGraph_p_failingMessage {
    name: "failingMessage";
    valueType: "Text";
    default: "{from} to {to}: {labels}, guard failed";
}

Parameter kitMachineGraph_p_layoutMessage {
    name: "layoutMessage";
    valueType: "Text";
    default: "The diagram cannot be drawn: {detail}";
}

Parameter kitMachineGraph_p_legendCurrentMessage {
    name: "legendCurrentMessage";
    valueType: "Text";
    default: "current state";
}

Parameter kitMachineGraph_p_legendEnabledMessage {
    name: "legendEnabledMessage";
    valueType: "Text";
    default: "enabled";
}

Parameter kitMachineGraph_p_legendTakenMessage {
    name: "legendTakenMessage";
    valueType: "Text";
    default: "last step";
}

Parameter kitMachineGraph_p_legendMaybeMessage {
    name: "legendMaybeMessage";
    valueType: "Text";
    default: "may be enabled";
}

Parameter kitMachineGraph_p_legendFailingMessage {
    name: "legendFailingMessage";
    valueType: "Text";
    default: "guard failed";
}

Body kitMachineGraph_n0 {
    form: ui::BodyForm.Element;
    element: kitMachineGraph_n0_el;
}

Element kitMachineGraph_n0_el {
    id: "n0";
    kind: ui::ElementKind.Graph;
    anchor: kitMachineGraph_n0_id;
    diagram: kitMachineGraph_n0_diagram;
    appearance: kitMachineGraph_n0_app;
    semantics: kitMachineGraph_n0_sem;
}

Binding kitMachineGraph_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Diagram kitMachineGraph_n0_diagram {
    graph: kitMachineGraph_n0_graph;
    current: kitMachineGraph_n0_current;
    enabled: kitMachineGraph_n0_enabled;
    taken: kitMachineGraph_n0_taken;
    maybe: kitMachineGraph_n0_maybe;
    failing: kitMachineGraph_n0_failing;
    messages: [kitMachineGraph_n0_nodeMessage, kitMachineGraph_n0_initialMessage, kitMachineGraph_n0_edgeMessage, kitMachineGraph_n0_maybeMessage, kitMachineGraph_n0_failingMessage, kitMachineGraph_n0_layoutMessage, kitMachineGraph_n0_legendCurrentMessage, kitMachineGraph_n0_legendEnabledMessage, kitMachineGraph_n0_legendTakenMessage, kitMachineGraph_n0_legendMaybeMessage, kitMachineGraph_n0_legendFailingMessage];
}

Binding kitMachineGraph_n0_graph {
    expression: "graph";
    dependencies: ["graph"];
}

Binding kitMachineGraph_n0_current {
    expression: "current";
    dependencies: ["current"];
}

Binding kitMachineGraph_n0_enabled {
    expression: "enabled";
    dependencies: ["enabled"];
}

Binding kitMachineGraph_n0_taken {
    expression: "taken";
    dependencies: ["taken"];
}

Binding kitMachineGraph_n0_maybe {
    expression: "maybe";
    dependencies: ["maybe"];
}

Binding kitMachineGraph_n0_failing {
    expression: "failing";
    dependencies: ["failing"];
}

MessageText kitMachineGraph_n0_nodeMessage {
    code: "node";
    text: kitMachineGraph_n0_nodeMessage_text;
}

TextRuns kitMachineGraph_n0_nodeMessage_text {
    runs: [kitMachineGraph_n0_nodeMessage_text_r0];
}

Run kitMachineGraph_n0_nodeMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_nodeMessage_text_r0_v;
}

Binding kitMachineGraph_n0_nodeMessage_text_r0_v {
    expression: "nodeMessage";
    dependencies: ["nodeMessage"];
}

MessageText kitMachineGraph_n0_initialMessage {
    code: "initial";
    text: kitMachineGraph_n0_initialMessage_text;
}

TextRuns kitMachineGraph_n0_initialMessage_text {
    runs: [kitMachineGraph_n0_initialMessage_text_r0];
}

Run kitMachineGraph_n0_initialMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_initialMessage_text_r0_v;
}

Binding kitMachineGraph_n0_initialMessage_text_r0_v {
    expression: "initialMessage";
    dependencies: ["initialMessage"];
}

MessageText kitMachineGraph_n0_edgeMessage {
    code: "edge";
    text: kitMachineGraph_n0_edgeMessage_text;
}

TextRuns kitMachineGraph_n0_edgeMessage_text {
    runs: [kitMachineGraph_n0_edgeMessage_text_r0];
}

Run kitMachineGraph_n0_edgeMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_edgeMessage_text_r0_v;
}

Binding kitMachineGraph_n0_edgeMessage_text_r0_v {
    expression: "edgeMessage";
    dependencies: ["edgeMessage"];
}

MessageText kitMachineGraph_n0_maybeMessage {
    code: "maybe";
    text: kitMachineGraph_n0_maybeMessage_text;
}

TextRuns kitMachineGraph_n0_maybeMessage_text {
    runs: [kitMachineGraph_n0_maybeMessage_text_r0];
}

Run kitMachineGraph_n0_maybeMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_maybeMessage_text_r0_v;
}

Binding kitMachineGraph_n0_maybeMessage_text_r0_v {
    expression: "maybeMessage";
    dependencies: ["maybeMessage"];
}

MessageText kitMachineGraph_n0_failingMessage {
    code: "failing";
    text: kitMachineGraph_n0_failingMessage_text;
}

TextRuns kitMachineGraph_n0_failingMessage_text {
    runs: [kitMachineGraph_n0_failingMessage_text_r0];
}

Run kitMachineGraph_n0_failingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_failingMessage_text_r0_v;
}

Binding kitMachineGraph_n0_failingMessage_text_r0_v {
    expression: "failingMessage";
    dependencies: ["failingMessage"];
}

MessageText kitMachineGraph_n0_layoutMessage {
    code: "layout";
    text: kitMachineGraph_n0_layoutMessage_text;
}

TextRuns kitMachineGraph_n0_layoutMessage_text {
    runs: [kitMachineGraph_n0_layoutMessage_text_r0];
}

Run kitMachineGraph_n0_layoutMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_layoutMessage_text_r0_v;
}

Binding kitMachineGraph_n0_layoutMessage_text_r0_v {
    expression: "layoutMessage";
    dependencies: ["layoutMessage"];
}

MessageText kitMachineGraph_n0_legendCurrentMessage {
    code: "legendCurrent";
    text: kitMachineGraph_n0_legendCurrentMessage_text;
}

TextRuns kitMachineGraph_n0_legendCurrentMessage_text {
    runs: [kitMachineGraph_n0_legendCurrentMessage_text_r0];
}

Run kitMachineGraph_n0_legendCurrentMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_legendCurrentMessage_text_r0_v;
}

Binding kitMachineGraph_n0_legendCurrentMessage_text_r0_v {
    expression: "legendCurrentMessage";
    dependencies: ["legendCurrentMessage"];
}

MessageText kitMachineGraph_n0_legendEnabledMessage {
    code: "legendEnabled";
    text: kitMachineGraph_n0_legendEnabledMessage_text;
}

TextRuns kitMachineGraph_n0_legendEnabledMessage_text {
    runs: [kitMachineGraph_n0_legendEnabledMessage_text_r0];
}

Run kitMachineGraph_n0_legendEnabledMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_legendEnabledMessage_text_r0_v;
}

Binding kitMachineGraph_n0_legendEnabledMessage_text_r0_v {
    expression: "legendEnabledMessage";
    dependencies: ["legendEnabledMessage"];
}

MessageText kitMachineGraph_n0_legendTakenMessage {
    code: "legendTaken";
    text: kitMachineGraph_n0_legendTakenMessage_text;
}

TextRuns kitMachineGraph_n0_legendTakenMessage_text {
    runs: [kitMachineGraph_n0_legendTakenMessage_text_r0];
}

Run kitMachineGraph_n0_legendTakenMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_legendTakenMessage_text_r0_v;
}

Binding kitMachineGraph_n0_legendTakenMessage_text_r0_v {
    expression: "legendTakenMessage";
    dependencies: ["legendTakenMessage"];
}

MessageText kitMachineGraph_n0_legendMaybeMessage {
    code: "legendMaybe";
    text: kitMachineGraph_n0_legendMaybeMessage_text;
}

TextRuns kitMachineGraph_n0_legendMaybeMessage_text {
    runs: [kitMachineGraph_n0_legendMaybeMessage_text_r0];
}

Run kitMachineGraph_n0_legendMaybeMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_legendMaybeMessage_text_r0_v;
}

Binding kitMachineGraph_n0_legendMaybeMessage_text_r0_v {
    expression: "legendMaybeMessage";
    dependencies: ["legendMaybeMessage"];
}

MessageText kitMachineGraph_n0_legendFailingMessage {
    code: "legendFailing";
    text: kitMachineGraph_n0_legendFailingMessage_text;
}

TextRuns kitMachineGraph_n0_legendFailingMessage_text {
    runs: [kitMachineGraph_n0_legendFailingMessage_text_r0];
}

Run kitMachineGraph_n0_legendFailingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_legendFailingMessage_text_r0_v;
}

Binding kitMachineGraph_n0_legendFailingMessage_text_r0_v {
    expression: "legendFailingMessage";
    dependencies: ["legendFailingMessage"];
}

Appearance kitMachineGraph_n0_app {
    variant: kitMachineGraph_n0_variant;
}

TextRuns kitMachineGraph_n0_variant {
    runs: [kitMachineGraph_n0_variant_r0];
}

Run kitMachineGraph_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-graph";
}

Semantics kitMachineGraph_n0_sem {
    label: kitMachineGraph_n0_label;
}

TextRuns kitMachineGraph_n0_label {
    runs: [kitMachineGraph_n0_label_r0];
}

Run kitMachineGraph_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitMachineGraph_n0_label_r0_v;
}

Binding kitMachineGraph_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
