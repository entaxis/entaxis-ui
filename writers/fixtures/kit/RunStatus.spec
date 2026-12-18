spec 0.1

package ui::kit

use ui::{Appearance, Argument, Binding, Body, Call, Choose, Component, Element, Parameter, Run, Semantics, SlotFill, TextRuns}

# The phase of a run in the page as a badge, toned by the phase, running as ok and failed as an error; its exit status once it has ended, after exitLabel; and the requirement keys its host admitted open, after openLabel, when there are any.
kitRunStatus : Component {
    symbol = "RunStatus"
    parameters = [kitRunStatus_p_id, kitRunStatus_p_run, kitRunStatus_p_exitLabel, kitRunStatus_p_openLabel]
    body = kitRunStatus_n0
}

kitRunStatus_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRunStatus_p_run : Parameter {
    name = "run"
    valueType = "ui::RunState"
}

kitRunStatus_p_exitLabel : Parameter {
    name = "exitLabel"
    valueType = "Text"
    default = "exit"
}

kitRunStatus_p_openLabel : Parameter {
    name = "openLabel"
    valueType = "Text"
    default = "admitted open:"
}

kitRunStatus_n0 : Body {
    form = Element
    element = kitRunStatus_n0_el
}

kitRunStatus_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitRunStatus_n0_id
    appearance = kitRunStatus_n0_app
    semantics = kitRunStatus_n0_sem
    children = [kitRunStatus_n1, kitRunStatus_n2, kitRunStatus_n4]
}

kitRunStatus_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRunStatus_n0_app : Appearance {
    variant = kitRunStatus_n0_variant
}

kitRunStatus_n0_variant : TextRuns {
    runs = [kitRunStatus_n0_variant_r0]
}

kitRunStatus_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-inline"
}

kitRunStatus_n0_sem : Semantics {
    role = Group
}

kitRunStatus_n1 : Body {
    form = Call
    call = kitRunStatus_n1_call
}

kitRunStatus_n1_call : Call {
    component = kitBadge
    arguments = [kitRunStatus_n1_a_id, kitRunStatus_n1_a_tone, kitRunStatus_n1_a_tones]
    slots = [kitRunStatus_n1_children]
}

kitRunStatus_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "phase"
}

kitRunStatus_n1_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = kitRunStatus_n1_a_tone_v
}

kitRunStatus_n1_a_tone_v : Binding {
    expression = "run.phase"
    dependencies = ["run.phase"]
}

kitRunStatus_n1_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Running=ok, Failed=error, *=neutral"
}

kitRunStatus_n1_children : SlotFill {
    slot = "children"
    content = [kitRunStatus_n1_text]
}

kitRunStatus_n1_text : Body {
    form = TextRuns
    runs = kitRunStatus_n1_runs
}

kitRunStatus_n1_runs : TextRuns {
    runs = [kitRunStatus_n1_r0]
}

kitRunStatus_n1_r0 : Run {
    form = Binding
    binding = kitRunStatus_n1_r0_v
}

kitRunStatus_n1_r0_v : Binding {
    expression = "run.phase"
    dependencies = ["run.phase"]
}

kitRunStatus_n2 : Body {
    form = Choose
    choose = kitRunStatus_n2_choose
}

kitRunStatus_n2_choose : Choose {
    predicate = kitRunStatus_n2_test
    thenBody = kitRunStatus_n3
}

kitRunStatus_n2_test : Binding {
    expression = "run.phase == Ended"
    resultType = "Bool"
    dependencies = ["run.phase"]
}

kitRunStatus_n3 : Body {
    form = Call
    call = kitRunStatus_n3_call
}

kitRunStatus_n3_call : Call {
    component = kitLabel
    arguments = [kitRunStatus_n3_a_id]
    slots = [kitRunStatus_n3_children]
}

kitRunStatus_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "exit"
}

kitRunStatus_n3_children : SlotFill {
    slot = "children"
    content = [kitRunStatus_n3_text]
}

kitRunStatus_n3_text : Body {
    form = TextRuns
    runs = kitRunStatus_n3_runs
}

kitRunStatus_n3_runs : TextRuns {
    runs = [kitRunStatus_n3_r0, kitRunStatus_n3_r1, kitRunStatus_n3_r2]
}

kitRunStatus_n3_r0 : Run {
    form = Binding
    binding = kitRunStatus_n3_r0_v
}

kitRunStatus_n3_r0_v : Binding {
    expression = "exitLabel"
    dependencies = ["exitLabel"]
}

kitRunStatus_n3_r1 : Run {
    form = Literal
    literal = " "
}

kitRunStatus_n3_r2 : Run {
    form = Binding
    binding = kitRunStatus_n3_r2_v
}

kitRunStatus_n3_r2_v : Binding {
    expression = "run.status"
    dependencies = ["run.status"]
}

kitRunStatus_n4 : Body {
    form = Choose
    choose = kitRunStatus_n4_choose
}

kitRunStatus_n4_choose : Choose {
    predicate = kitRunStatus_n4_test
    thenBody = kitRunStatus_n5
}

kitRunStatus_n4_test : Binding {
    expression = "count(run.open) > 0"
    resultType = "Bool"
    dependencies = ["run.open"]
}

kitRunStatus_n5 : Body {
    form = Call
    call = kitRunStatus_n5_call
}

kitRunStatus_n5_call : Call {
    component = kitLabel
    arguments = [kitRunStatus_n5_a_id]
    slots = [kitRunStatus_n5_children]
}

kitRunStatus_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "open"
}

kitRunStatus_n5_children : SlotFill {
    slot = "children"
    content = [kitRunStatus_n5_text]
}

kitRunStatus_n5_text : Body {
    form = TextRuns
    runs = kitRunStatus_n5_runs
}

kitRunStatus_n5_runs : TextRuns {
    runs = [kitRunStatus_n5_r0, kitRunStatus_n5_r1, kitRunStatus_n5_r2]
}

kitRunStatus_n5_r0 : Run {
    form = Binding
    binding = kitRunStatus_n5_r0_v
}

kitRunStatus_n5_r0_v : Binding {
    expression = "openLabel"
    dependencies = ["openLabel"]
}

kitRunStatus_n5_r1 : Run {
    form = Literal
    literal = " "
}

kitRunStatus_n5_r2 : Run {
    form = Binding
    binding = kitRunStatus_n5_r2_v
}

kitRunStatus_n5_r2_v : Binding {
    expression = "run.open"
    dependencies = ["run.open"]
}
