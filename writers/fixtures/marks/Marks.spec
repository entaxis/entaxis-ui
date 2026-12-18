spec 0.1

package marks

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The machine of each type a service serves, drawn when the page is built from the service's model and marked with values the model gives then - for a state with transitions to itself, the state as current, the first transition as the step taken, its transitions to itself as guards that cannot be decided now and its transitions into Deleted as guards that stopped with an error - so a legend lists the marks in use. A type without a machine shows nothing.
marks : Component {
    symbol = "Marks"
    parameters = [marks_p_title, marks_p_service]
    body = marks_n0
}

marks_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

marks_p_service : Parameter {
    name = "service"
    valueType = "ui::Service"
}

marks_n0 : Body {
    form = Call
    call = marks_n0_call
}

marks_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [marks_n0_a_id]
    slots = [marks_n0_children]
}

marks_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "marks"
}

marks_n0_children : SlotFill {
    slot = "children"
    content = [marks_n1, marks_n2]
}

marks_n1 : Body {
    form = Call
    call = marks_n1_call
}

marks_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [marks_n1_a_id]
    slots = [marks_n1_children]
}

marks_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

marks_n1_children : SlotFill {
    slot = "children"
    content = [marks_n1_text]
}

marks_n1_text : Body {
    form = TextRuns
    runs = marks_n1_runs
}

marks_n1_runs : TextRuns {
    runs = [marks_n1_r0]
}

marks_n1_r0 : Run {
    form = Binding
    binding = marks_n1_r0_v
}

marks_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

marks_n2 : Body {
    form = Repeat
    repeat = marks_n2_repeat
}

marks_n2_repeat : Repeat {
    collection = marks_n2_of
    item = "t"
    key = marks_n3_key
    body = marks_n3
}

marks_n2_of : Binding {
    expression = "service.types"
    resultType = "List"
    dependencies = ["service.types"]
}

marks_n3_key : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

marks_n3 : Body {
    form = Call
    call = marks_n3_call
}

marks_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [marks_n3_a_id]
    slots = [marks_n3_children]
}

marks_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "type"
}

marks_n3_children : SlotFill {
    slot = "children"
    content = [marks_n4]
}

marks_n4 : Body {
    form = Choose
    choose = marks_n4_choose
}

marks_n4_choose : Choose {
    predicate = marks_n4_test
    thenBody = marks_n5
}

marks_n4_test : Binding {
    expression = "t.stateField != \"\""
    resultType = "Bool"
    dependencies = ["t.stateField"]
}

marks_n5 : Body {
    form = Repeat
    repeat = marks_n5_repeat
}

marks_n5_repeat : Repeat {
    collection = marks_n5_of
    item = "a"
    keyBy = Index
    body = marks_n6
}

marks_n5_of : Binding {
    expression = "t.graph.edges"
    resultType = "List"
    dependencies = ["t.graph.edges"]
}

marks_n6 : Body {
    form = Call
    call = marks_n6_call
}

marks_n6_call : Call {
    component = ui::kit::kitStack
    arguments = [marks_n6_a_id]
    slots = [marks_n6_children]
}

marks_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "loop"
}

marks_n6_children : SlotFill {
    slot = "children"
    content = [marks_n7]
}

marks_n7 : Body {
    form = Choose
    choose = marks_n7_choose
}

marks_n7_choose : Choose {
    predicate = marks_n7_test
    thenBody = marks_n8
}

marks_n7_test : Binding {
    expression = "a.from == a.to"
    resultType = "Bool"
    dependencies = ["a.from", "a.to"]
}

marks_n8 : Body {
    form = Repeat
    repeat = marks_n8_repeat
}

marks_n8_repeat : Repeat {
    collection = marks_n8_of
    item = "b"
    keyBy = Index
    body = marks_n9
}

marks_n8_of : Binding {
    expression = "t.graph.edges"
    resultType = "List"
    dependencies = ["t.graph.edges"]
}

marks_n9 : Body {
    form = Call
    call = marks_n9_call
}

marks_n9_call : Call {
    component = ui::kit::kitStack
    arguments = [marks_n9_a_id]
    slots = [marks_n9_children]
}

marks_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "gone"
}

marks_n9_children : SlotFill {
    slot = "children"
    content = [marks_n10]
}

marks_n10 : Body {
    form = Choose
    choose = marks_n10_choose
}

marks_n10_choose : Choose {
    predicate = marks_n10_test
    thenBody = marks_n11
}

marks_n10_test : Binding {
    expression = "b.from == a.from"
    resultType = "Bool"
    dependencies = ["b.from", "a.from"]
}

marks_n11 : Body {
    form = Choose
    choose = marks_n11_choose
}

marks_n11_choose : Choose {
    predicate = marks_n11_test
    thenBody = marks_n12
}

marks_n11_test : Binding {
    expression = "b.to == \"Deleted\""
    resultType = "Bool"
    dependencies = ["b.to"]
}

marks_n12 : Body {
    form = Call
    call = marks_n12_call
}

marks_n12_call : Call {
    component = ui::kit::kitMachineGraph
    arguments = [marks_n12_a_id, marks_n12_a_label, marks_n12_a_graph, marks_n12_a_current, marks_n12_a_taken, marks_n12_a_maybe, marks_n12_a_failing]
}

marks_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "graph"
}

marks_n12_a_label : Argument {
    parameter = "label"
    form = Binding
    value = marks_n12_a_label_v
}

marks_n12_a_label_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

marks_n12_a_graph : Argument {
    parameter = "graph"
    form = Binding
    value = marks_n12_a_graph_v
}

marks_n12_a_graph_v : Binding {
    expression = "t.graph"
    dependencies = ["t.graph"]
}

marks_n12_a_current : Argument {
    parameter = "current"
    form = Binding
    value = marks_n12_a_current_v
}

marks_n12_a_current_v : Binding {
    expression = "a.from"
    dependencies = ["a.from"]
}

marks_n12_a_taken : Argument {
    parameter = "taken"
    form = Binding
    value = marks_n12_a_taken_v
}

marks_n12_a_taken_v : Binding {
    expression = "0"
}

marks_n12_a_maybe : Argument {
    parameter = "maybe"
    form = Binding
    value = marks_n12_a_maybe_v
}

marks_n12_a_maybe_v : Binding {
    expression = "a.transitions"
    dependencies = ["a.transitions"]
}

marks_n12_a_failing : Argument {
    parameter = "failing"
    form = Binding
    value = marks_n12_a_failing_v
}

marks_n12_a_failing_v : Binding {
    expression = "b.transitions"
    dependencies = ["b.transitions"]
}
