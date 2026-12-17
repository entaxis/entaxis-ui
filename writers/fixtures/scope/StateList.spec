spec 0.1

package scope

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The states of a machine, the initial one marked.
stateList : Component {
    symbol = "StateList"
    parameters = [stateList_p_machine]
    body = stateList_n0
}

stateList_p_machine : Parameter {
    name = "machine"
    valueType = "Machine"
}

stateList_n0 : Body {
    form = Call
    call = stateList_n0_call
}

stateList_n0_call : Call {
    component = ui::kit::kitCollection
    arguments = [stateList_n0_a_id, stateList_n0_a_label]
    slots = [stateList_n0_children]
}

stateList_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "states"
}

stateList_n0_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "States"
}

stateList_n0_children : SlotFill {
    slot = "children"
    content = [stateList_n1]
}

stateList_n1 : Body {
    form = Repeat
    repeat = stateList_n1_repeat
}

stateList_n1_repeat : Repeat {
    collection = stateList_n1_of
    item = "state"
    key = stateList_n2_key
    body = stateList_n2
}

stateList_n1_of : Binding {
    expression = "machine.states"
    resultType = "List"
    dependencies = ["machine.states"]
}

stateList_n2_key : Binding {
    expression = "state"
    dependencies = ["state"]
}

stateList_n2 : Body {
    form = Call
    call = stateList_n2_call
}

stateList_n2_call : Call {
    component = ui::kit::kitInline
    arguments = [stateList_n2_a_id]
    slots = [stateList_n2_children]
}

stateList_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

stateList_n2_children : SlotFill {
    slot = "children"
    content = [stateList_n3, stateList_n4]
}

stateList_n3 : Body {
    form = Call
    call = stateList_n3_call
}

stateList_n3_call : Call {
    component = ui::kit::kitBadge
    arguments = [stateList_n3_a_id]
    slots = [stateList_n3_children]
}

stateList_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

stateList_n3_children : SlotFill {
    slot = "children"
    content = [stateList_n3_text]
}

stateList_n3_text : Body {
    form = TextRuns
    runs = stateList_n3_runs
}

stateList_n3_runs : TextRuns {
    runs = [stateList_n3_r0]
}

stateList_n3_r0 : Run {
    form = Binding
    binding = stateList_n3_r0_v
}

stateList_n3_r0_v : Binding {
    expression = "state"
    dependencies = ["state"]
}

stateList_n4 : Body {
    form = Choose
    choose = stateList_n4_choose
}

stateList_n4_choose : Choose {
    predicate = stateList_n4_test
    thenBody = stateList_n5
}

stateList_n4_test : Binding {
    expression = "state == machine.initial"
    resultType = "Bool"
    dependencies = ["state", "machine.initial"]
}

stateList_n5 : Body {
    form = Call
    call = stateList_n5_call
}

stateList_n5_call : Call {
    component = ui::kit::kitBadge
    arguments = [stateList_n5_a_id]
    slots = [stateList_n5_children]
}

stateList_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "initial"
}

stateList_n5_children : SlotFill {
    slot = "children"
    content = [stateList_n5_text]
}

stateList_n5_text : Body {
    form = TextRuns
    runs = stateList_n5_runs
}

stateList_n5_runs : TextRuns {
    runs = [stateList_n5_r0]
}

stateList_n5_r0 : Run {
    form = Literal
    literal = "initial"
}
