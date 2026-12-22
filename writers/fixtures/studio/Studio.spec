spec 0.1

package studio

use ui::{Argument, Binding, Body, Call, Choose, Component, EventBinding, MessageText, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# The types a studio serves and a simulation of each, read from the studio's own routes under _/studio, none of them under api/, and a form that forgets the first type.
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
    content = [studio_n1, studio_n2, studio_n4]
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
    form = Call
    call = studio_n2_call
}

studio_n2_call : Call {
    component = ui::kit::kitForm
    arguments = [studio_n2_a_id, studio_n2_a_label]
    slots = [studio_n2_children]
    as = "forget"
    events = [studio_n2_submit]
}

studio_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "forget"
}

studio_n2_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Forget the first type"
}

studio_n2_submit : EventBinding {
    event = Submit
    action = studioForget
    concurrency = Exclusive
}

studio_n2_children : SlotFill {
    slot = "children"
    content = [studio_n3]
}

studio_n3 : Body {
    form = Call
    call = studio_n3_call
}

studio_n3_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [studio_n3_a_id, studio_n3_a_variant]
    slots = [studio_n3_children]
}

studio_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

studio_n3_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

studio_n3_children : SlotFill {
    slot = "children"
    content = [studio_n3_text]
}

studio_n3_text : Body {
    form = TextRuns
    runs = studio_n3_runs
}

studio_n3_runs : TextRuns {
    runs = [studio_n3_r0]
}

studio_n3_r0 : Run {
    form = Literal
    literal = "Forget the first type"
}

studio_n4 : Body {
    form = Query
    query = studio_n4_query
}

studio_n4_query : Query {
    source = studioTypes
    as = "types"
    body = studio_n5
    messages = [studio_n4_httpMessage, studio_n4_httpTextMessage, studio_n4_httpEmptyMessage, studio_n4_networkMessage, studio_n4_answerMessage, studio_n4_inputMessage]
}

studio_n4_httpMessage : MessageText {
    code = "http"
    text = studio_n4_httpMessage_text
}

studio_n4_httpMessage_text : TextRuns {
    runs = [studio_n4_httpMessage_text_r0]
}

studio_n4_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

studio_n4_httpTextMessage : MessageText {
    code = "httpText"
    text = studio_n4_httpTextMessage_text
}

studio_n4_httpTextMessage_text : TextRuns {
    runs = [studio_n4_httpTextMessage_text_r0]
}

studio_n4_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

studio_n4_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = studio_n4_httpEmptyMessage_text
}

studio_n4_httpEmptyMessage_text : TextRuns {
    runs = [studio_n4_httpEmptyMessage_text_r0]
}

studio_n4_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

studio_n4_networkMessage : MessageText {
    code = "network"
    text = studio_n4_networkMessage_text
}

studio_n4_networkMessage_text : TextRuns {
    runs = [studio_n4_networkMessage_text_r0]
}

studio_n4_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

studio_n4_answerMessage : MessageText {
    code = "answer"
    text = studio_n4_answerMessage_text
}

studio_n4_answerMessage_text : TextRuns {
    runs = [studio_n4_answerMessage_text_r0]
}

studio_n4_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

studio_n4_inputMessage : MessageText {
    code = "input"
    text = studio_n4_inputMessage_text
}

studio_n4_inputMessage_text : TextRuns {
    runs = [studio_n4_inputMessage_text_r0]
}

studio_n4_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

studio_n5 : Body {
    form = Call
    call = studio_n5_call
}

studio_n5_call : Call {
    component = ui::kit::kitStack
    arguments = [studio_n5_a_id]
    slots = [studio_n5_children]
}

studio_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

studio_n5_children : SlotFill {
    slot = "children"
    content = [studio_n6, studio_n8]
}

studio_n6 : Body {
    form = Choose
    choose = studio_n6_choose
}

studio_n6_choose : Choose {
    predicate = studio_n6_test
    thenBody = studio_n7
}

studio_n6_test : Binding {
    expression = "types.phase == Failed"
    resultType = "Bool"
    dependencies = ["types.phase"]
}

studio_n7 : Body {
    form = Call
    call = studio_n7_call
}

studio_n7_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [studio_n7_a_id]
    slots = [studio_n7_children]
}

studio_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

studio_n7_children : SlotFill {
    slot = "children"
    content = [studio_n7_text]
}

studio_n7_text : Body {
    form = TextRuns
    runs = studio_n7_runs
}

studio_n7_runs : TextRuns {
    runs = [studio_n7_r0, studio_n7_r1]
}

studio_n7_r0 : Run {
    form = Literal
    literal = "Could not read the types: "
}

studio_n7_r1 : Run {
    form = Binding
    binding = studio_n7_r1_v
}

studio_n7_r1_v : Binding {
    expression = "types.error"
    dependencies = ["types.error"]
}

studio_n8 : Body {
    form = Call
    call = studio_n8_call
}

studio_n8_call : Call {
    component = ui::kit::kitCollection
    arguments = [studio_n8_a_id, studio_n8_a_label]
    slots = [studio_n8_children]
}

studio_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "types"
}

studio_n8_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Types"
}

studio_n8_children : SlotFill {
    slot = "children"
    content = [studio_n9]
}

studio_n9 : Body {
    form = Repeat
    repeat = studio_n9_repeat
}

studio_n9_repeat : Repeat {
    collection = studio_n9_of
    item = "t"
    key = studio_key_k
    body = studio_n10
}

studio_n9_of : Binding {
    expression = "types.data"
    resultType = "List"
    dependencies = ["types.data"]
}

studio_key_k : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

studio_n10 : Body {
    form = Call
    call = studio_n10_call
}

studio_n10_call : Call {
    component = ui::kit::kitStack
    arguments = [studio_n10_a_id]
    slots = [studio_n10_children]
}

studio_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "type"
}

studio_n10_children : SlotFill {
    slot = "children"
    content = [studio_n11, studio_n12]
}

studio_n11 : Body {
    form = Call
    call = studio_n11_call
}

studio_n11_call : Call {
    component = ui::kit::kitParagraph
    arguments = [studio_n11_a_id]
    slots = [studio_n11_children]
}

studio_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

studio_n11_children : SlotFill {
    slot = "children"
    content = [studio_n11_text]
}

studio_n11_text : Body {
    form = TextRuns
    runs = studio_n11_runs
}

studio_n11_runs : TextRuns {
    runs = [studio_n11_r0]
}

studio_n11_r0 : Run {
    form = Binding
    binding = studio_n11_r0_v
}

studio_n11_r0_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

studio_n12 : Body {
    form = Query
    query = studio_n12_query
}

studio_n12_query : Query {
    source = studioSim
    arguments = [studio_n12_a_type]
    as = "sim"
    body = studio_n13
    messages = [studio_n12_httpMessage, studio_n12_httpTextMessage, studio_n12_httpEmptyMessage, studio_n12_networkMessage, studio_n12_answerMessage, studio_n12_inputMessage]
}

studio_n12_a_type : Argument {
    parameter = "type"
    form = Binding
    value = studio_n12_a_type_v
}

studio_n12_a_type_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

studio_n12_httpMessage : MessageText {
    code = "http"
    text = studio_n12_httpMessage_text
}

studio_n12_httpMessage_text : TextRuns {
    runs = [studio_n12_httpMessage_text_r0]
}

studio_n12_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

studio_n12_httpTextMessage : MessageText {
    code = "httpText"
    text = studio_n12_httpTextMessage_text
}

studio_n12_httpTextMessage_text : TextRuns {
    runs = [studio_n12_httpTextMessage_text_r0]
}

studio_n12_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

studio_n12_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = studio_n12_httpEmptyMessage_text
}

studio_n12_httpEmptyMessage_text : TextRuns {
    runs = [studio_n12_httpEmptyMessage_text_r0]
}

studio_n12_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

studio_n12_networkMessage : MessageText {
    code = "network"
    text = studio_n12_networkMessage_text
}

studio_n12_networkMessage_text : TextRuns {
    runs = [studio_n12_networkMessage_text_r0]
}

studio_n12_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

studio_n12_answerMessage : MessageText {
    code = "answer"
    text = studio_n12_answerMessage_text
}

studio_n12_answerMessage_text : TextRuns {
    runs = [studio_n12_answerMessage_text_r0]
}

studio_n12_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

studio_n12_inputMessage : MessageText {
    code = "input"
    text = studio_n12_inputMessage_text
}

studio_n12_inputMessage_text : TextRuns {
    runs = [studio_n12_inputMessage_text_r0]
}

studio_n12_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

studio_n13 : Body {
    form = Call
    call = studio_n13_call
}

studio_n13_call : Call {
    component = ui::kit::kitStack
    arguments = [studio_n13_a_id]
    slots = [studio_n13_children]
}

studio_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim"
}

studio_n13_children : SlotFill {
    slot = "children"
    content = [studio_n14, studio_n16]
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
    expression = "sim.phase == Failed"
    resultType = "Bool"
    dependencies = ["sim.phase"]
}

studio_n15 : Body {
    form = Call
    call = studio_n15_call
}

studio_n15_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [studio_n15_a_id]
    slots = [studio_n15_children]
}

studio_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim-error"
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
    runs = [studio_n15_r0, studio_n15_r1, studio_n15_r2, studio_n15_r3]
}

studio_n15_r0 : Run {
    form = Literal
    literal = "Could not simulate "
}

studio_n15_r1 : Run {
    form = Binding
    binding = studio_n15_r1_v
}

studio_n15_r1_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

studio_n15_r2 : Run {
    form = Literal
    literal = ": "
}

studio_n15_r3 : Run {
    form = Binding
    binding = studio_n15_r3_v
}

studio_n15_r3_v : Binding {
    expression = "sim.error"
    dependencies = ["sim.error"]
}

studio_n16 : Body {
    form = Choose
    choose = studio_n16_choose
}

studio_n16_choose : Choose {
    predicate = studio_n16_test
    thenBody = studio_n17
}

studio_n16_test : Binding {
    expression = "sim.phase == Ready"
    resultType = "Bool"
    dependencies = ["sim.phase"]
}

studio_n17 : Body {
    form = Call
    call = studio_n17_call
}

studio_n17_call : Call {
    component = ui::kit::kitParagraph
    arguments = [studio_n17_a_id]
    slots = [studio_n17_children]
}

studio_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

studio_n17_children : SlotFill {
    slot = "children"
    content = [studio_n17_text]
}

studio_n17_text : Body {
    form = TextRuns
    runs = studio_n17_runs
}

studio_n17_runs : TextRuns {
    runs = [studio_n17_r0, studio_n17_r1, studio_n17_r2]
}

studio_n17_r0 : Run {
    form = Binding
    binding = studio_n17_r0_v
}

studio_n17_r0_v : Binding {
    expression = "sim.data.steps"
    dependencies = ["sim.data.steps"]
}

studio_n17_r1 : Run {
    form = Literal
    literal = " steps to "
}

studio_n17_r2 : Run {
    form = Binding
    binding = studio_n17_r2_v
}

studio_n17_r2_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}
