spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# One instance on spec-service/4, its lifecycle state, its params, state fields and lets by name (a let nobody knows shown as unknown), the run error of each let that stopped, and the form of each operation it admits now, with the note unknownNote when whether the operation moves depends on what the form gives.
instanceView4 : Component {
    symbol = "InstanceView4"
    parameters = [instanceView4_p_type, instanceView4_p_instance, instanceView4_p_unknownNote]
    body = instanceView4_n0
}

instanceView4_p_type : Parameter {
    name = "type"
    valueType = "ui::ServiceType"
}

instanceView4_p_instance : Parameter {
    name = "instance"
    valueType = "ui::ServiceInstance4"
}

instanceView4_p_unknownNote : Parameter {
    name = "unknownNote"
    valueType = "Text"
    default = "depends on your inputs"
}

instanceView4_n0 : Body {
    form = Call
    call = instanceView4_n0_call
}

instanceView4_n0_call : Call {
    component = ui::kit::kitCard
    arguments = [instanceView4_n0_a_id]
    slots = [instanceView4_n0_children]
}

instanceView4_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instance"
}

instanceView4_n0_children : SlotFill {
    slot = "children"
    content = [instanceView4_n1, instanceView4_n5, instanceView4_n16, instanceView4_n25]
}

instanceView4_n1 : Body {
    form = Call
    call = instanceView4_n1_call
}

instanceView4_n1_call : Call {
    component = ui::kit::kitInline
    arguments = [instanceView4_n1_a_id]
    slots = [instanceView4_n1_children]
}

instanceView4_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

instanceView4_n1_children : SlotFill {
    slot = "children"
    content = [instanceView4_n2, instanceView4_n3]
}

instanceView4_n2 : Body {
    form = Call
    call = instanceView4_n2_call
}

instanceView4_n2_call : Call {
    component = ui::kit::kitSubheading
    arguments = [instanceView4_n2_a_id]
    slots = [instanceView4_n2_children]
}

instanceView4_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "id"
}

instanceView4_n2_children : SlotFill {
    slot = "children"
    content = [instanceView4_n2_text]
}

instanceView4_n2_text : Body {
    form = TextRuns
    runs = instanceView4_n2_runs
}

instanceView4_n2_runs : TextRuns {
    runs = [instanceView4_n2_r0]
}

instanceView4_n2_r0 : Run {
    form = Binding
    binding = instanceView4_n2_r0_v
}

instanceView4_n2_r0_v : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

instanceView4_n3 : Body {
    form = Choose
    choose = instanceView4_n3_choose
}

instanceView4_n3_choose : Choose {
    predicate = instanceView4_n3_test
    thenBody = instanceView4_n4
}

instanceView4_n3_test : Binding {
    expression = "instance.lifecycle != \"\""
    resultType = "Bool"
    dependencies = ["instance.lifecycle"]
}

instanceView4_n4 : Body {
    form = Call
    call = instanceView4_n4_call
}

instanceView4_n4_call : Call {
    component = ui::kit::kitBadge
    arguments = [instanceView4_n4_a_id]
    slots = [instanceView4_n4_children]
}

instanceView4_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

instanceView4_n4_children : SlotFill {
    slot = "children"
    content = [instanceView4_n4_text]
}

instanceView4_n4_text : Body {
    form = TextRuns
    runs = instanceView4_n4_runs
}

instanceView4_n4_runs : TextRuns {
    runs = [instanceView4_n4_r0]
}

instanceView4_n4_r0 : Run {
    form = Binding
    binding = instanceView4_n4_r0_v
}

instanceView4_n4_r0_v : Binding {
    expression = "instance.lifecycle"
    dependencies = ["instance.lifecycle"]
}

instanceView4_n5 : Body {
    form = Call
    call = instanceView4_n5_call
}

instanceView4_n5_call : Call {
    component = ui::kit::kitCollection
    arguments = [instanceView4_n5_a_id, instanceView4_n5_a_label]
    slots = [instanceView4_n5_children]
}

instanceView4_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "values"
}

instanceView4_n5_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Values"
}

instanceView4_n5_children : SlotFill {
    slot = "children"
    content = [instanceView4_n6, instanceView4_n8, instanceView4_n10, instanceView4_n12, instanceView4_n14]
}

instanceView4_n6 : Body {
    form = Repeat
    repeat = instanceView4_n6_repeat
}

instanceView4_n6_repeat : Repeat {
    collection = instanceView4_n6_of
    item = "param"
    key = instanceView_four_key_h
    body = instanceView4_n7
}

instanceView4_n6_of : Binding {
    expression = "instance.params"
    resultType = "List"
    dependencies = ["instance.params"]
}

instanceView_four_key_h : Binding {
    expression = "param.field"
    dependencies = ["param.field"]
}

instanceView4_n7 : Body {
    form = Call
    call = instanceView4_n7_call
}

instanceView4_n7_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView4_n7_a_id]
    slots = [instanceView4_n7_children]
}

instanceView4_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "param"
}

instanceView4_n7_children : SlotFill {
    slot = "children"
    content = [instanceView4_n7_text]
}

instanceView4_n7_text : Body {
    form = TextRuns
    runs = instanceView4_n7_runs
}

instanceView4_n7_runs : TextRuns {
    runs = [instanceView4_n7_r0, instanceView4_n7_r1, instanceView4_n7_r2]
}

instanceView4_n7_r0 : Run {
    form = Binding
    binding = instanceView4_n7_r0_v
}

instanceView4_n7_r0_v : Binding {
    expression = "param.field"
    dependencies = ["param.field"]
}

instanceView4_n7_r1 : Run {
    form = Literal
    literal = " = "
}

instanceView4_n7_r2 : Run {
    form = Binding
    binding = instanceView4_n7_r2_v
}

instanceView4_n7_r2_v : Binding {
    expression = "param.value"
    dependencies = ["param.value"]
}

instanceView4_n8 : Body {
    form = Repeat
    repeat = instanceView4_n8_repeat
}

instanceView4_n8_repeat : Repeat {
    collection = instanceView4_n8_of
    item = "entry"
    key = instanceView_four_key_j
    body = instanceView4_n9
}

instanceView4_n8_of : Binding {
    expression = "instance.state"
    resultType = "List"
    dependencies = ["instance.state"]
}

instanceView_four_key_j : Binding {
    expression = "entry.field"
    dependencies = ["entry.field"]
}

instanceView4_n9 : Body {
    form = Call
    call = instanceView4_n9_call
}

instanceView4_n9_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView4_n9_a_id]
    slots = [instanceView4_n9_children]
}

instanceView4_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

instanceView4_n9_children : SlotFill {
    slot = "children"
    content = [instanceView4_n9_text]
}

instanceView4_n9_text : Body {
    form = TextRuns
    runs = instanceView4_n9_runs
}

instanceView4_n9_runs : TextRuns {
    runs = [instanceView4_n9_r0, instanceView4_n9_r1, instanceView4_n9_r2]
}

instanceView4_n9_r0 : Run {
    form = Binding
    binding = instanceView4_n9_r0_v
}

instanceView4_n9_r0_v : Binding {
    expression = "entry.field"
    dependencies = ["entry.field"]
}

instanceView4_n9_r1 : Run {
    form = Literal
    literal = " = "
}

instanceView4_n9_r2 : Run {
    form = Binding
    binding = instanceView4_n9_r2_v
}

instanceView4_n9_r2_v : Binding {
    expression = "entry.value"
    dependencies = ["entry.value"]
}

instanceView4_n10 : Body {
    form = Repeat
    repeat = instanceView4_n10_repeat
}

instanceView4_n10_repeat : Repeat {
    collection = instanceView4_n10_of
    item = "computed"
    key = instanceView_four_key_l
    body = instanceView4_n11
}

instanceView4_n10_of : Binding {
    expression = "instance.lets"
    resultType = "List"
    dependencies = ["instance.lets"]
}

instanceView_four_key_l : Binding {
    expression = "computed.field"
    dependencies = ["computed.field"]
}

instanceView4_n11 : Body {
    form = Call
    call = instanceView4_n11_call
}

instanceView4_n11_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView4_n11_a_id]
    slots = [instanceView4_n11_children]
}

instanceView4_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "let"
}

instanceView4_n11_children : SlotFill {
    slot = "children"
    content = [instanceView4_n11_text]
}

instanceView4_n11_text : Body {
    form = TextRuns
    runs = instanceView4_n11_runs
}

instanceView4_n11_runs : TextRuns {
    runs = [instanceView4_n11_r0, instanceView4_n11_r1, instanceView4_n11_r2]
}

instanceView4_n11_r0 : Run {
    form = Binding
    binding = instanceView4_n11_r0_v
}

instanceView4_n11_r0_v : Binding {
    expression = "computed.field"
    dependencies = ["computed.field"]
}

instanceView4_n11_r1 : Run {
    form = Literal
    literal = " = "
}

instanceView4_n11_r2 : Run {
    form = Binding
    binding = instanceView4_n11_r2_v
}

instanceView4_n11_r2_v : Binding {
    expression = "computed.value"
    dependencies = ["computed.value"]
}

instanceView4_n12 : Body {
    form = Repeat
    repeat = instanceView4_n12_repeat
}

instanceView4_n12_repeat : Repeat {
    collection = instanceView4_n12_of
    item = "recordField"
    key = instanceView_four_key_n
    body = instanceView4_n13
}

instanceView4_n12_of : Binding {
    expression = "instance.fields"
    resultType = "List"
    dependencies = ["instance.fields"]
}

instanceView_four_key_n : Binding {
    expression = "recordField.field"
    dependencies = ["recordField.field"]
}

instanceView4_n13 : Body {
    form = Call
    call = instanceView4_n13_call
}

instanceView4_n13_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView4_n13_a_id]
    slots = [instanceView4_n13_children]
}

instanceView4_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field"
}

instanceView4_n13_children : SlotFill {
    slot = "children"
    content = [instanceView4_n13_text]
}

instanceView4_n13_text : Body {
    form = TextRuns
    runs = instanceView4_n13_runs
}

instanceView4_n13_runs : TextRuns {
    runs = [instanceView4_n13_r0, instanceView4_n13_r1, instanceView4_n13_r2]
}

instanceView4_n13_r0 : Run {
    form = Binding
    binding = instanceView4_n13_r0_v
}

instanceView4_n13_r0_v : Binding {
    expression = "recordField.field"
    dependencies = ["recordField.field"]
}

instanceView4_n13_r1 : Run {
    form = Literal
    literal = " = "
}

instanceView4_n13_r2 : Run {
    form = Binding
    binding = instanceView4_n13_r2_v
}

instanceView4_n13_r2_v : Binding {
    expression = "recordField.value"
    dependencies = ["recordField.value"]
}

instanceView4_n14 : Body {
    form = Repeat
    repeat = instanceView4_n14_repeat
}

instanceView4_n14_repeat : Repeat {
    collection = instanceView4_n14_of
    item = "failure"
    key = instanceView_four_key_p
    body = instanceView4_n15
}

instanceView4_n14_of : Binding {
    expression = "instance.runErrors"
    resultType = "List"
    dependencies = ["instance.runErrors"]
}

instanceView_four_key_p : Binding {
    expression = "failure.field"
    dependencies = ["failure.field"]
}

instanceView4_n15 : Body {
    form = Call
    call = instanceView4_n15_call
}

instanceView4_n15_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView4_n15_a_id]
    slots = [instanceView4_n15_children]
}

instanceView4_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run-error"
}

instanceView4_n15_children : SlotFill {
    slot = "children"
    content = [instanceView4_n15_text]
}

instanceView4_n15_text : Body {
    form = TextRuns
    runs = instanceView4_n15_runs
}

instanceView4_n15_runs : TextRuns {
    runs = [instanceView4_n15_r0, instanceView4_n15_r1, instanceView4_n15_r2, instanceView4_n15_r3, instanceView4_n15_r4]
}

instanceView4_n15_r0 : Run {
    form = Binding
    binding = instanceView4_n15_r0_v
}

instanceView4_n15_r0_v : Binding {
    expression = "failure.field"
    dependencies = ["failure.field"]
}

instanceView4_n15_r1 : Run {
    form = Literal
    literal = ": run error "
}

instanceView4_n15_r2 : Run {
    form = Binding
    binding = instanceView4_n15_r2_v
}

instanceView4_n15_r2_v : Binding {
    expression = "failure.runError.code"
    dependencies = ["failure.runError.code"]
}

instanceView4_n15_r3 : Run {
    form = Literal
    literal = ": "
}

instanceView4_n15_r4 : Run {
    form = Binding
    binding = instanceView4_n15_r4_v
}

instanceView4_n15_r4_v : Binding {
    expression = "failure.runError.message"
    dependencies = ["failure.runError.message"]
}

instanceView4_n16 : Body {
    form = Call
    call = instanceView4_n16_call
}

instanceView4_n16_call : Call {
    component = ui::kit::kitStack
    arguments = [instanceView4_n16_a_id]
    slots = [instanceView4_n16_children]
}

instanceView4_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "commands"
}

instanceView4_n16_children : SlotFill {
    slot = "children"
    content = [instanceView4_n17]
}

instanceView4_n17 : Body {
    form = Repeat
    repeat = instanceView4_n17_repeat
}

instanceView4_n17_repeat : Repeat {
    collection = instanceView4_n17_of
    item = "command"
    key = instanceView_four_key_s
    body = instanceView4_n18
}

instanceView4_n17_of : Binding {
    expression = "instance.commands"
    resultType = "List"
    dependencies = ["instance.commands"]
}

instanceView_four_key_s : Binding {
    expression = "command.name"
    dependencies = ["command.name"]
}

instanceView4_n18 : Body {
    form = Call
    call = instanceView4_n18_call
}

instanceView4_n18_call : Call {
    component = ui::kit::kitStack
    arguments = [instanceView4_n18_a_id]
    slots = [instanceView4_n18_children]
}

instanceView4_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "command"
}

instanceView4_n18_children : SlotFill {
    slot = "children"
    content = [instanceView4_n19, instanceView4_n21]
}

instanceView4_n19 : Body {
    form = Choose
    choose = instanceView4_n19_choose
}

instanceView4_n19_choose : Choose {
    predicate = instanceView4_n19_test
    thenBody = instanceView4_n20
}

instanceView4_n19_test : Binding {
    expression = "command.unknown"
    resultType = "Bool"
    dependencies = ["command.unknown"]
}

instanceView4_n20 : Body {
    form = Call
    call = instanceView4_n20_call
}

instanceView4_n20_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView4_n20_a_id]
    slots = [instanceView4_n20_children]
}

instanceView4_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unknown"
}

instanceView4_n20_children : SlotFill {
    slot = "children"
    content = [instanceView4_n20_text]
}

instanceView4_n20_text : Body {
    form = TextRuns
    runs = instanceView4_n20_runs
}

instanceView4_n20_runs : TextRuns {
    runs = [instanceView4_n20_r0]
}

instanceView4_n20_r0 : Run {
    form = Binding
    binding = instanceView4_n20_r0_v
}

instanceView4_n20_r0_v : Binding {
    expression = "unknownNote"
    dependencies = ["unknownNote"]
}

instanceView4_n21 : Body {
    form = Repeat
    repeat = instanceView4_n21_repeat
}

instanceView4_n21_repeat : Repeat {
    collection = instanceView4_n21_of
    item = "event"
    key = instanceView_four_key_w
    body = instanceView4_n22
}

instanceView4_n21_of : Binding {
    expression = "type.events"
    resultType = "List"
    dependencies = ["type.events"]
}

instanceView_four_key_w : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

instanceView4_n22 : Body {
    form = Call
    call = instanceView4_n22_call
}

instanceView4_n22_call : Call {
    component = ui::kit::kitStack
    arguments = [instanceView4_n22_a_id]
    slots = [instanceView4_n22_children]
}

instanceView4_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "operation"
}

instanceView4_n22_children : SlotFill {
    slot = "children"
    content = [instanceView4_n23]
}

instanceView4_n23 : Body {
    form = Choose
    choose = instanceView4_n23_choose
}

instanceView4_n23_choose : Choose {
    predicate = instanceView4_n23_test
    thenBody = instanceView4_n24
}

instanceView4_n23_test : Binding {
    expression = "event.name == command.name"
    resultType = "Bool"
    dependencies = ["event.name", "command.name"]
}

instanceView4_n24 : Body {
    form = Call
    call = instanceView4_n24_call
}

instanceView4_n24_call : Call {
    component = eventForm4
    arguments = [instanceView4_n24_a_type, instanceView4_n24_a_instance, instanceView4_n24_a_event]
}

instanceView4_n24_a_type : Argument {
    parameter = "type"
    form = Binding
    value = instanceView4_n24_a_type_v
}

instanceView4_n24_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

instanceView4_n24_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = instanceView4_n24_a_instance_v
}

instanceView4_n24_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}

instanceView4_n24_a_event : Argument {
    parameter = "event"
    form = Binding
    value = instanceView4_n24_a_event_v
}

instanceView4_n24_a_event_v : Binding {
    expression = "event"
    dependencies = ["event"]
}

instanceView4_n25 : Body {
    form = Call
    call = instanceView4_n25_call
}

instanceView4_n25_call : Call {
    component = ui::kit::kitStack
    arguments = [instanceView4_n25_a_id]
    slots = [instanceView4_n25_children]
}

instanceView4_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "queries"
}

instanceView4_n25_children : SlotFill {
    slot = "children"
    content = [instanceView4_n26]
}

instanceView4_n26 : Body {
    form = Repeat
    repeat = instanceView4_n26_repeat
}

instanceView4_n26_repeat : Repeat {
    collection = instanceView4_n26_of
    item = "query"
    key = instanceView_four_key_ab
    body = instanceView4_n27
}

instanceView4_n26_of : Binding {
    expression = "instance.queries"
    resultType = "List"
    dependencies = ["instance.queries"]
}

instanceView_four_key_ab : Binding {
    expression = "query.name"
    dependencies = ["query.name"]
}

instanceView4_n27 : Body {
    form = Call
    call = instanceView4_n27_call
}

instanceView4_n27_call : Call {
    component = ui::kit::kitStack
    arguments = [instanceView4_n27_a_id]
    slots = [instanceView4_n27_children]
}

instanceView4_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "query"
}

instanceView4_n27_children : SlotFill {
    slot = "children"
    content = [instanceView4_n28, instanceView4_n30]
}

instanceView4_n28 : Body {
    form = Choose
    choose = instanceView4_n28_choose
}

instanceView4_n28_choose : Choose {
    predicate = instanceView4_n28_test
    thenBody = instanceView4_n29
}

instanceView4_n28_test : Binding {
    expression = "query.unknown"
    resultType = "Bool"
    dependencies = ["query.unknown"]
}

instanceView4_n29 : Body {
    form = Call
    call = instanceView4_n29_call
}

instanceView4_n29_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView4_n29_a_id]
    slots = [instanceView4_n29_children]
}

instanceView4_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unknown"
}

instanceView4_n29_children : SlotFill {
    slot = "children"
    content = [instanceView4_n29_text]
}

instanceView4_n29_text : Body {
    form = TextRuns
    runs = instanceView4_n29_runs
}

instanceView4_n29_runs : TextRuns {
    runs = [instanceView4_n29_r0]
}

instanceView4_n29_r0 : Run {
    form = Binding
    binding = instanceView4_n29_r0_v
}

instanceView4_n29_r0_v : Binding {
    expression = "unknownNote"
    dependencies = ["unknownNote"]
}

instanceView4_n30 : Body {
    form = Repeat
    repeat = instanceView4_n30_repeat
}

instanceView4_n30_repeat : Repeat {
    collection = instanceView4_n30_of
    item = "event"
    key = instanceView_four_key_af
    body = instanceView4_n31
}

instanceView4_n30_of : Binding {
    expression = "type.events"
    resultType = "List"
    dependencies = ["type.events"]
}

instanceView_four_key_af : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

instanceView4_n31 : Body {
    form = Call
    call = instanceView4_n31_call
}

instanceView4_n31_call : Call {
    component = ui::kit::kitStack
    arguments = [instanceView4_n31_a_id]
    slots = [instanceView4_n31_children]
}

instanceView4_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "operation"
}

instanceView4_n31_children : SlotFill {
    slot = "children"
    content = [instanceView4_n32]
}

instanceView4_n32 : Body {
    form = Choose
    choose = instanceView4_n32_choose
}

instanceView4_n32_choose : Choose {
    predicate = instanceView4_n32_test
    thenBody = instanceView4_n33
}

instanceView4_n32_test : Binding {
    expression = "event.name == query.name"
    resultType = "Bool"
    dependencies = ["event.name", "query.name"]
}

instanceView4_n33 : Body {
    form = Call
    call = instanceView4_n33_call
}

instanceView4_n33_call : Call {
    component = eventForm4
    arguments = [instanceView4_n33_a_type, instanceView4_n33_a_instance, instanceView4_n33_a_event]
}

instanceView4_n33_a_type : Argument {
    parameter = "type"
    form = Binding
    value = instanceView4_n33_a_type_v
}

instanceView4_n33_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

instanceView4_n33_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = instanceView4_n33_a_instance_v
}

instanceView4_n33_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}

instanceView4_n33_a_event : Argument {
    parameter = "event"
    form = Binding
    value = instanceView4_n33_a_event_v
}

instanceView4_n33_a_event_v : Binding {
    expression = "event"
    dependencies = ["event"]
}
