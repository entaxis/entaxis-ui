spec 0.1

package runs

use ui::{Appearance, Argument, Binding, Body, Component, Element, EventBinding, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The button that runs the scenario of its row; it stands in no form, so it sends the action itself.
runButton : Component {
    symbol = "RunButton"
    parameters = [runButton_p_id, runButton_p_scenario, runButton_p_label]
    slots = [runButton_s_children]
    body = runButton_n0
}

runButton_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

runButton_p_scenario : Parameter {
    name = "scenario"
    valueType = "Text"
}

runButton_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

runButton_s_children : SlotDecl {
    name = "children"
    content = Inline
}

runButton_n0 : Body {
    form = Element
    element = runButton_n0_el
}

runButton_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = runButton_n0_id
    text = runButton_n0_runs
    appearance = runButton_n0_app
    semantics = runButton_n0_sem
    events = [runButton_n0_press]
}

runButton_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

runButton_n0_runs : TextRuns {
    runs = [runButton_n0_r0]
}

runButton_n0_r0 : Run {
    form = SlotRef
    slot = runButton_n0_r0_slot
}

runButton_n0_r0_slot : SlotRef {
    name = "children"
}

runButton_n0_app : Appearance {
    variant = runButton_n0_variant
    emphasis = runButton_n0_emphasis
}

runButton_n0_variant : TextRuns {
    runs = [runButton_n0_variant_r0]
}

runButton_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-submit"
}

runButton_n0_emphasis : TextRuns {
    runs = [runButton_n0_emphasis_r0]
}

runButton_n0_emphasis_r0 : Run {
    form = Literal
    literal = "secondary"
}

runButton_n0_sem : Semantics {
    role = Button
    control = ActionButton
    label = runButton_n0_label
}

runButton_n0_label : TextRuns {
    runs = [runButton_n0_label_r0]
}

runButton_n0_label_r0 : Run {
    form = Binding
    binding = runButton_n0_label_r0_v
}

runButton_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

runButton_n0_press : EventBinding {
    event = Press
    action = runScenario
    arguments = [runButton_n0_x_scenario]
    concurrency = Exclusive
}

runButton_n0_x_scenario : Argument {
    parameter = "scenario"
    form = Binding
    value = runButton_n0_x_scenario_v
}

runButton_n0_x_scenario_v : Binding {
    expression = "scenario"
    dependencies = ["scenario"]
}
