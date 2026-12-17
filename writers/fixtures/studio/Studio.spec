spec 0.1

package studio

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# The types a studio serves and a simulation of each, read from the studio's own routes under _/studio, none of them under api/.
studio : Component {
    symbol = "Studio"
    parameters = [studio_p_title]
    body = studio_n0
}

studio_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

studio_n0 : Body {
    form = Call
    call = studio_n0_call
}

studio_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [studio_n0_a_id]
    slots = [studio_n0_children]
}

studio_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "studio"
}

studio_n0_children : SlotFill {
    slot = "children"
    content = [studio_n1, studio_n2]
}

studio_n1 : Body {
    form = Call
    call = studio_n1_call
}

studio_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [studio_n1_a_id]
    slots = [studio_n1_children]
}

studio_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

studio_n1_children : SlotFill {
    slot = "children"
    content = [studio_n1_text]
}

studio_n1_text : Body {
    form = TextRuns
    runs = studio_n1_runs
}

studio_n1_runs : TextRuns {
    runs = [studio_n1_r0]
}

studio_n1_r0 : Run {
    form = Binding
    binding = studio_n1_r0_v
}

studio_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

studio_n2 : Body {
    form = Query
    query = studio_n2_query
}

studio_n2_query : Query {
    source = studioTypes
    as = "types"
    body = studio_n3
    messages = [studio_n2_httpMessage, studio_n2_httpTextMessage, studio_n2_httpEmptyMessage, studio_n2_networkMessage, studio_n2_answerMessage, studio_n2_inputMessage]
}

studio_n2_httpMessage : MessageText {
    code = "http"
    text = studio_n2_httpMessage_text
}

studio_n2_httpMessage_text : TextRuns {
    runs = [studio_n2_httpMessage_text_r0]
}

studio_n2_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

studio_n2_httpTextMessage : MessageText {
    code = "httpText"
    text = studio_n2_httpTextMessage_text
}

studio_n2_httpTextMessage_text : TextRuns {
    runs = [studio_n2_httpTextMessage_text_r0]
}

studio_n2_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

studio_n2_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = studio_n2_httpEmptyMessage_text
}

studio_n2_httpEmptyMessage_text : TextRuns {
    runs = [studio_n2_httpEmptyMessage_text_r0]
}

studio_n2_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

studio_n2_networkMessage : MessageText {
    code = "network"
    text = studio_n2_networkMessage_text
}

studio_n2_networkMessage_text : TextRuns {
    runs = [studio_n2_networkMessage_text_r0]
}

studio_n2_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

studio_n2_answerMessage : MessageText {
    code = "answer"
    text = studio_n2_answerMessage_text
}

studio_n2_answerMessage_text : TextRuns {
    runs = [studio_n2_answerMessage_text_r0]
}

studio_n2_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

studio_n2_inputMessage : MessageText {
    code = "input"
    text = studio_n2_inputMessage_text
}

studio_n2_inputMessage_text : TextRuns {
    runs = [studio_n2_inputMessage_text_r0]
}

studio_n2_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

studio_n3 : Body {
    form = Call
    call = studio_n3_call
}

studio_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [studio_n3_a_id]
    slots = [studio_n3_children]
}

studio_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

studio_n3_children : SlotFill {
    slot = "children"
    content = [studio_n4, studio_n6]
}

studio_n4 : Body {
    form = Choose
    choose = studio_n4_choose
}

studio_n4_choose : Choose {
    predicate = studio_n4_test
    thenBody = studio_n5
}

studio_n4_test : Binding {
    expression = "types.phase == Failed"
    resultType = "Bool"
    dependencies = ["types.phase"]
}

studio_n5 : Body {
    form = Call
    call = studio_n5_call
}

studio_n5_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [studio_n5_a_id]
    slots = [studio_n5_children]
}

studio_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

studio_n5_children : SlotFill {
    slot = "children"
    content = [studio_n5_text]
}

studio_n5_text : Body {
    form = TextRuns
    runs = studio_n5_runs
}

studio_n5_runs : TextRuns {
    runs = [studio_n5_r0, studio_n5_r1]
}

studio_n5_r0 : Run {
    form = Literal
    literal = "Could not read the types: "
}

studio_n5_r1 : Run {
    form = Binding
    binding = studio_n5_r1_v
}

studio_n5_r1_v : Binding {
    expression = "types.error"
    dependencies = ["types.error"]
}

studio_n6 : Body {
    form = Call
    call = studio_n6_call
}

studio_n6_call : Call {
    component = ui::kit::kitCollection
    arguments = [studio_n6_a_id, studio_n6_a_label]
    slots = [studio_n6_children]
}

studio_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "types"
}

studio_n6_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Types"
}

studio_n6_children : SlotFill {
    slot = "children"
    content = [studio_n7]
}

studio_n7 : Body {
    form = Repeat
    repeat = studio_n7_repeat
}

studio_n7_repeat : Repeat {
    collection = studio_n7_of
    item = "t"
    key = studio_n8_key
    body = studio_n8
}

studio_n7_of : Binding {
    expression = "types.data"
    resultType = "List"
    dependencies = ["types.data"]
}

studio_n8_key : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

studio_n8 : Body {
    form = Call
    call = studio_n8_call
}

studio_n8_call : Call {
    component = ui::kit::kitStack
    arguments = [studio_n8_a_id]
    slots = [studio_n8_children]
}

studio_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "type"
}

studio_n8_children : SlotFill {
    slot = "children"
    content = [studio_n9, studio_n10]
}

studio_n9 : Body {
    form = Call
    call = studio_n9_call
}

studio_n9_call : Call {
    component = ui::kit::kitParagraph
    arguments = [studio_n9_a_id]
    slots = [studio_n9_children]
}

studio_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

studio_n9_children : SlotFill {
    slot = "children"
    content = [studio_n9_text]
}

studio_n9_text : Body {
    form = TextRuns
    runs = studio_n9_runs
}

studio_n9_runs : TextRuns {
    runs = [studio_n9_r0]
}

studio_n9_r0 : Run {
    form = Binding
    binding = studio_n9_r0_v
}

studio_n9_r0_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

studio_n10 : Body {
    form = Query
    query = studio_n10_query
}

studio_n10_query : Query {
    source = studioSim
    arguments = [studio_n10_a_type]
    as = "sim"
    body = studio_n11
    messages = [studio_n10_httpMessage, studio_n10_httpTextMessage, studio_n10_httpEmptyMessage, studio_n10_networkMessage, studio_n10_answerMessage, studio_n10_inputMessage]
}

studio_n10_a_type : Argument {
    parameter = "type"
    form = Binding
    value = studio_n10_a_type_v
}

studio_n10_a_type_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

studio_n10_httpMessage : MessageText {
    code = "http"
    text = studio_n10_httpMessage_text
}

studio_n10_httpMessage_text : TextRuns {
    runs = [studio_n10_httpMessage_text_r0]
}

studio_n10_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

studio_n10_httpTextMessage : MessageText {
    code = "httpText"
    text = studio_n10_httpTextMessage_text
}

studio_n10_httpTextMessage_text : TextRuns {
    runs = [studio_n10_httpTextMessage_text_r0]
}

studio_n10_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

studio_n10_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = studio_n10_httpEmptyMessage_text
}

studio_n10_httpEmptyMessage_text : TextRuns {
    runs = [studio_n10_httpEmptyMessage_text_r0]
}

studio_n10_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

studio_n10_networkMessage : MessageText {
    code = "network"
    text = studio_n10_networkMessage_text
}

studio_n10_networkMessage_text : TextRuns {
    runs = [studio_n10_networkMessage_text_r0]
}

studio_n10_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

studio_n10_answerMessage : MessageText {
    code = "answer"
    text = studio_n10_answerMessage_text
}

studio_n10_answerMessage_text : TextRuns {
    runs = [studio_n10_answerMessage_text_r0]
}

studio_n10_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

studio_n10_inputMessage : MessageText {
    code = "input"
    text = studio_n10_inputMessage_text
}

studio_n10_inputMessage_text : TextRuns {
    runs = [studio_n10_inputMessage_text_r0]
}

studio_n10_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

studio_n11 : Body {
    form = Call
    call = studio_n11_call
}

studio_n11_call : Call {
    component = ui::kit::kitStack
    arguments = [studio_n11_a_id]
    slots = [studio_n11_children]
}

studio_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim"
}

studio_n11_children : SlotFill {
    slot = "children"
    content = [studio_n12, studio_n14]
}

studio_n12 : Body {
    form = Choose
    choose = studio_n12_choose
}

studio_n12_choose : Choose {
    predicate = studio_n12_test
    thenBody = studio_n13
}

studio_n12_test : Binding {
    expression = "sim.phase == Failed"
    resultType = "Bool"
    dependencies = ["sim.phase"]
}

studio_n13 : Body {
    form = Call
    call = studio_n13_call
}

studio_n13_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [studio_n13_a_id]
    slots = [studio_n13_children]
}

studio_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim-error"
}

studio_n13_children : SlotFill {
    slot = "children"
    content = [studio_n13_text]
}

studio_n13_text : Body {
    form = TextRuns
    runs = studio_n13_runs
}

studio_n13_runs : TextRuns {
    runs = [studio_n13_r0, studio_n13_r1, studio_n13_r2, studio_n13_r3]
}

studio_n13_r0 : Run {
    form = Literal
    literal = "Could not simulate "
}

studio_n13_r1 : Run {
    form = Binding
    binding = studio_n13_r1_v
}

studio_n13_r1_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

studio_n13_r2 : Run {
    form = Literal
    literal = ": "
}

studio_n13_r3 : Run {
    form = Binding
    binding = studio_n13_r3_v
}

studio_n13_r3_v : Binding {
    expression = "sim.error"
    dependencies = ["sim.error"]
}

studio_n14 : Body {
    form = Choose
    choose = studio_n14_choose
}

studio_n14_choose : Choose {
    predicate = studio_n14_test
    thenBody = studio_n15
}

studio_n14_test : Binding {
    expression = "sim.phase == Ready"
    resultType = "Bool"
    dependencies = ["sim.phase"]
}

studio_n15 : Body {
    form = Call
    call = studio_n15_call
}

studio_n15_call : Call {
    component = ui::kit::kitParagraph
    arguments = [studio_n15_a_id]
    slots = [studio_n15_children]
}

studio_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

studio_n15_children : SlotFill {
    slot = "children"
    content = [studio_n15_text]
}

studio_n15_text : Body {
    form = TextRuns
    runs = studio_n15_runs
}

studio_n15_runs : TextRuns {
    runs = [studio_n15_r0, studio_n15_r1, studio_n15_r2]
}

studio_n15_r0 : Run {
    form = Binding
    binding = studio_n15_r0_v
}

studio_n15_r0_v : Binding {
    expression = "sim.data.steps"
    dependencies = ["sim.data.steps"]
}

studio_n15_r1 : Run {
    form = Literal
    literal = " steps to "
}

studio_n15_r2 : Run {
    form = Binding
    binding = studio_n15_r2_v
}

studio_n15_r2_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}
