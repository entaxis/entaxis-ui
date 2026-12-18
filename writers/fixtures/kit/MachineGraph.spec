spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Diagram, Element, MessageText, Parameter, Run, Semantics, TextRuns}

# A state machine's graph, its states as nodes and one edge per pair of states a transition joins, drawn where the layout library places them; the current state, the transitions enabled now, the one the last step took, those whose guard cannot be decided now and those whose guard stopped with an error are marked from data, and each mark may be left out, so a graph without marks shows the machine alone. Under the drawing a legend lists the marks a node or an edge carries. nodeMessage names a node by its id, initialMessage the initial node, edgeMessage an edge by its states and its labels, maybeMessage and failingMessage an edge whose guard is undecided or failed, the legend messages the legend's entries, and layoutMessage says why a graph known at run time alone is not drawn.
kitMachineGraph : Component {
    symbol = "MachineGraph"
    parameters = [kitMachineGraph_p_id, kitMachineGraph_p_label, kitMachineGraph_p_graph, kitMachineGraph_p_current, kitMachineGraph_p_enabled, kitMachineGraph_p_taken, kitMachineGraph_p_maybe, kitMachineGraph_p_failing, kitMachineGraph_p_nodeMessage, kitMachineGraph_p_initialMessage, kitMachineGraph_p_edgeMessage, kitMachineGraph_p_maybeMessage, kitMachineGraph_p_failingMessage, kitMachineGraph_p_layoutMessage, kitMachineGraph_p_legendCurrentMessage, kitMachineGraph_p_legendEnabledMessage, kitMachineGraph_p_legendTakenMessage, kitMachineGraph_p_legendMaybeMessage, kitMachineGraph_p_legendFailingMessage]
    body = kitMachineGraph_n0
}

kitMachineGraph_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitMachineGraph_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitMachineGraph_p_graph : Parameter {
    name = "graph"
    valueType = "ui::StateGraph"
}

kitMachineGraph_p_current : Parameter {
    name = "current"
    valueType = "Option<Text>"
}

kitMachineGraph_p_enabled : Parameter {
    name = "enabled"
    valueType = "Option<List<Natural>>"
}

kitMachineGraph_p_taken : Parameter {
    name = "taken"
    valueType = "Option<Natural>"
}

kitMachineGraph_p_maybe : Parameter {
    name = "maybe"
    valueType = "Option<List<Natural>>"
}

kitMachineGraph_p_failing : Parameter {
    name = "failing"
    valueType = "Option<List<Natural>>"
}

kitMachineGraph_p_nodeMessage : Parameter {
    name = "nodeMessage"
    valueType = "Text"
    default = "{id}"
}

kitMachineGraph_p_initialMessage : Parameter {
    name = "initialMessage"
    valueType = "Text"
    default = "{id}, initial"
}

kitMachineGraph_p_edgeMessage : Parameter {
    name = "edgeMessage"
    valueType = "Text"
    default = "{from} to {to}: {labels}"
}

kitMachineGraph_p_maybeMessage : Parameter {
    name = "maybeMessage"
    valueType = "Text"
    default = "{from} to {to}: {labels}, may be enabled"
}

kitMachineGraph_p_failingMessage : Parameter {
    name = "failingMessage"
    valueType = "Text"
    default = "{from} to {to}: {labels}, guard failed"
}

kitMachineGraph_p_layoutMessage : Parameter {
    name = "layoutMessage"
    valueType = "Text"
    default = "The diagram cannot be drawn: {detail}"
}

kitMachineGraph_p_legendCurrentMessage : Parameter {
    name = "legendCurrentMessage"
    valueType = "Text"
    default = "current state"
}

kitMachineGraph_p_legendEnabledMessage : Parameter {
    name = "legendEnabledMessage"
    valueType = "Text"
    default = "enabled"
}

kitMachineGraph_p_legendTakenMessage : Parameter {
    name = "legendTakenMessage"
    valueType = "Text"
    default = "last step"
}

kitMachineGraph_p_legendMaybeMessage : Parameter {
    name = "legendMaybeMessage"
    valueType = "Text"
    default = "may be enabled"
}

kitMachineGraph_p_legendFailingMessage : Parameter {
    name = "legendFailingMessage"
    valueType = "Text"
    default = "guard failed"
}

kitMachineGraph_n0 : Body {
    form = Element
    element = kitMachineGraph_n0_el
}

kitMachineGraph_n0_el : Element {
    id = "n0"
    kind = Graph
    anchor = kitMachineGraph_n0_id
    diagram = kitMachineGraph_n0_diagram
    appearance = kitMachineGraph_n0_app
    semantics = kitMachineGraph_n0_sem
}

kitMachineGraph_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitMachineGraph_n0_diagram : Diagram {
    graph = kitMachineGraph_n0_graph
    current = kitMachineGraph_n0_current
    enabled = kitMachineGraph_n0_enabled
    taken = kitMachineGraph_n0_taken
    maybe = kitMachineGraph_n0_maybe
    failing = kitMachineGraph_n0_failing
    messages = [kitMachineGraph_n0_nodeMessage, kitMachineGraph_n0_initialMessage, kitMachineGraph_n0_edgeMessage, kitMachineGraph_n0_maybeMessage, kitMachineGraph_n0_failingMessage, kitMachineGraph_n0_layoutMessage, kitMachineGraph_n0_legendCurrentMessage, kitMachineGraph_n0_legendEnabledMessage, kitMachineGraph_n0_legendTakenMessage, kitMachineGraph_n0_legendMaybeMessage, kitMachineGraph_n0_legendFailingMessage]
}

kitMachineGraph_n0_graph : Binding {
    expression = "graph"
    dependencies = ["graph"]
}

kitMachineGraph_n0_current : Binding {
    expression = "current"
    dependencies = ["current"]
}

kitMachineGraph_n0_enabled : Binding {
    expression = "enabled"
    dependencies = ["enabled"]
}

kitMachineGraph_n0_taken : Binding {
    expression = "taken"
    dependencies = ["taken"]
}

kitMachineGraph_n0_maybe : Binding {
    expression = "maybe"
    dependencies = ["maybe"]
}

kitMachineGraph_n0_failing : Binding {
    expression = "failing"
    dependencies = ["failing"]
}

kitMachineGraph_n0_nodeMessage : MessageText {
    code = "node"
    text = kitMachineGraph_n0_nodeMessage_text
}

kitMachineGraph_n0_nodeMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_nodeMessage_text_r0]
}

kitMachineGraph_n0_nodeMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_nodeMessage_text_r0_v
}

kitMachineGraph_n0_nodeMessage_text_r0_v : Binding {
    expression = "nodeMessage"
    dependencies = ["nodeMessage"]
}

kitMachineGraph_n0_initialMessage : MessageText {
    code = "initial"
    text = kitMachineGraph_n0_initialMessage_text
}

kitMachineGraph_n0_initialMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_initialMessage_text_r0]
}

kitMachineGraph_n0_initialMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_initialMessage_text_r0_v
}

kitMachineGraph_n0_initialMessage_text_r0_v : Binding {
    expression = "initialMessage"
    dependencies = ["initialMessage"]
}

kitMachineGraph_n0_edgeMessage : MessageText {
    code = "edge"
    text = kitMachineGraph_n0_edgeMessage_text
}

kitMachineGraph_n0_edgeMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_edgeMessage_text_r0]
}

kitMachineGraph_n0_edgeMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_edgeMessage_text_r0_v
}

kitMachineGraph_n0_edgeMessage_text_r0_v : Binding {
    expression = "edgeMessage"
    dependencies = ["edgeMessage"]
}

kitMachineGraph_n0_maybeMessage : MessageText {
    code = "maybe"
    text = kitMachineGraph_n0_maybeMessage_text
}

kitMachineGraph_n0_maybeMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_maybeMessage_text_r0]
}

kitMachineGraph_n0_maybeMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_maybeMessage_text_r0_v
}

kitMachineGraph_n0_maybeMessage_text_r0_v : Binding {
    expression = "maybeMessage"
    dependencies = ["maybeMessage"]
}

kitMachineGraph_n0_failingMessage : MessageText {
    code = "failing"
    text = kitMachineGraph_n0_failingMessage_text
}

kitMachineGraph_n0_failingMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_failingMessage_text_r0]
}

kitMachineGraph_n0_failingMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_failingMessage_text_r0_v
}

kitMachineGraph_n0_failingMessage_text_r0_v : Binding {
    expression = "failingMessage"
    dependencies = ["failingMessage"]
}

kitMachineGraph_n0_layoutMessage : MessageText {
    code = "layout"
    text = kitMachineGraph_n0_layoutMessage_text
}

kitMachineGraph_n0_layoutMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_layoutMessage_text_r0]
}

kitMachineGraph_n0_layoutMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_layoutMessage_text_r0_v
}

kitMachineGraph_n0_layoutMessage_text_r0_v : Binding {
    expression = "layoutMessage"
    dependencies = ["layoutMessage"]
}

kitMachineGraph_n0_legendCurrentMessage : MessageText {
    code = "legendCurrent"
    text = kitMachineGraph_n0_legendCurrentMessage_text
}

kitMachineGraph_n0_legendCurrentMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_legendCurrentMessage_text_r0]
}

kitMachineGraph_n0_legendCurrentMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_legendCurrentMessage_text_r0_v
}

kitMachineGraph_n0_legendCurrentMessage_text_r0_v : Binding {
    expression = "legendCurrentMessage"
    dependencies = ["legendCurrentMessage"]
}

kitMachineGraph_n0_legendEnabledMessage : MessageText {
    code = "legendEnabled"
    text = kitMachineGraph_n0_legendEnabledMessage_text
}

kitMachineGraph_n0_legendEnabledMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_legendEnabledMessage_text_r0]
}

kitMachineGraph_n0_legendEnabledMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_legendEnabledMessage_text_r0_v
}

kitMachineGraph_n0_legendEnabledMessage_text_r0_v : Binding {
    expression = "legendEnabledMessage"
    dependencies = ["legendEnabledMessage"]
}

kitMachineGraph_n0_legendTakenMessage : MessageText {
    code = "legendTaken"
    text = kitMachineGraph_n0_legendTakenMessage_text
}

kitMachineGraph_n0_legendTakenMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_legendTakenMessage_text_r0]
}

kitMachineGraph_n0_legendTakenMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_legendTakenMessage_text_r0_v
}

kitMachineGraph_n0_legendTakenMessage_text_r0_v : Binding {
    expression = "legendTakenMessage"
    dependencies = ["legendTakenMessage"]
}

kitMachineGraph_n0_legendMaybeMessage : MessageText {
    code = "legendMaybe"
    text = kitMachineGraph_n0_legendMaybeMessage_text
}

kitMachineGraph_n0_legendMaybeMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_legendMaybeMessage_text_r0]
}

kitMachineGraph_n0_legendMaybeMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_legendMaybeMessage_text_r0_v
}

kitMachineGraph_n0_legendMaybeMessage_text_r0_v : Binding {
    expression = "legendMaybeMessage"
    dependencies = ["legendMaybeMessage"]
}

kitMachineGraph_n0_legendFailingMessage : MessageText {
    code = "legendFailing"
    text = kitMachineGraph_n0_legendFailingMessage_text
}

kitMachineGraph_n0_legendFailingMessage_text : TextRuns {
    runs = [kitMachineGraph_n0_legendFailingMessage_text_r0]
}

kitMachineGraph_n0_legendFailingMessage_text_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_legendFailingMessage_text_r0_v
}

kitMachineGraph_n0_legendFailingMessage_text_r0_v : Binding {
    expression = "legendFailingMessage"
    dependencies = ["legendFailingMessage"]
}

kitMachineGraph_n0_app : Appearance {
    variant = kitMachineGraph_n0_variant
}

kitMachineGraph_n0_variant : TextRuns {
    runs = [kitMachineGraph_n0_variant_r0]
}

kitMachineGraph_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-graph"
}

kitMachineGraph_n0_sem : Semantics {
    label = kitMachineGraph_n0_label
}

kitMachineGraph_n0_label : TextRuns {
    runs = [kitMachineGraph_n0_label_r0]
}

kitMachineGraph_n0_label_r0 : Run {
    form = Binding
    binding = kitMachineGraph_n0_label_r0_v
}

kitMachineGraph_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
