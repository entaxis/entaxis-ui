spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Diagram, Element, MessageText, Parameter, Run, Semantics, TextRuns}

# A state machine's graph, its states as nodes and one edge per pair of states a transition joins, drawn where the layout library places them; the current state, the transitions enabled now and the one the last step took are marked from data, and each mark may be left out, so a graph without marks shows the machine alone. nodeMessage names a node by its id, initialMessage the initial node, edgeMessage an edge by its states and its labels, and layoutMessage says why a graph known at run time alone is not drawn.
kitMachineGraph : Component {
    symbol = "MachineGraph"
    parameters = [kitMachineGraph_p_id, kitMachineGraph_p_label, kitMachineGraph_p_graph, kitMachineGraph_p_current, kitMachineGraph_p_enabled, kitMachineGraph_p_taken, kitMachineGraph_p_nodeMessage, kitMachineGraph_p_initialMessage, kitMachineGraph_p_edgeMessage, kitMachineGraph_p_layoutMessage]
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

kitMachineGraph_p_layoutMessage : Parameter {
    name = "layoutMessage"
    valueType = "Text"
    default = "The diagram cannot be drawn: {detail}"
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
    messages = [kitMachineGraph_n0_nodeMessage, kitMachineGraph_n0_initialMessage, kitMachineGraph_n0_edgeMessage, kitMachineGraph_n0_layoutMessage]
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
