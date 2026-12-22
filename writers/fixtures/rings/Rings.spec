spec 0.1

package rings

use ui::{Argument, Binding, Body, Call, Component, MessageText, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# Two rings; the parts of a machine by status, counted when the page is built, and the visits of a day by result, which the page reads from its service, each part's tone given by its result.
rings : Component {
    symbol = "Rings"
    parameters = [rings_p_parts]
    body = rings_n0
}

rings_p_parts : Parameter {
    name = "parts"
    valueType = "List<shop::Part>"
}

rings_n0 : Body {
    form = Call
    call = rings_n0_call
}

rings_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [rings_n0_a_id]
    slots = [rings_n0_children]
}

rings_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rings"
}

rings_n0_children : SlotFill {
    slot = "children"
    content = [rings_n1, rings_n5]
}

rings_n1 : Body {
    form = Call
    call = rings_n1_call
}

rings_n1_call : Call {
    component = ui::kit::kitRingChart
    arguments = [rings_n1_a_id, rings_n1_a_label]
    slots = [rings_n1_children]
}

rings_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

rings_n1_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "parts"
}

rings_n1_children : SlotFill {
    slot = "children"
    content = [rings_n2, rings_n3, rings_n4]
}

rings_n2 : Body {
    form = Call
    call = rings_n2_call
}

rings_n2_call : Call {
    component = ui::kit::kitRingSlice
    arguments = [rings_n2_a_id, rings_n2_a_value, rings_n2_a_tone]
    slots = [rings_n2_children]
}

rings_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "planned"
}

rings_n2_a_value : Argument {
    parameter = "value"
    form = Binding
    value = rings_n2_a_value_v
}

rings_n2_a_value_v : Binding {
    expression = "count(parts.status, Planned)"
    dependencies = ["parts.status"]
}

rings_n2_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "warn"
}

rings_n2_children : SlotFill {
    slot = "children"
    content = [rings_n2_text]
}

rings_n2_text : Body {
    form = TextRuns
    runs = rings_n2_runs
}

rings_n2_runs : TextRuns {
    runs = [rings_n2_r0]
}

rings_n2_r0 : Run {
    form = Literal
    literal = "Planned"
}

rings_n3 : Body {
    form = Call
    call = rings_n3_call
}

rings_n3_call : Call {
    component = ui::kit::kitRingSlice
    arguments = [rings_n3_a_id, rings_n3_a_value, rings_n3_a_tone]
    slots = [rings_n3_children]
}

rings_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "built"
}

rings_n3_a_value : Argument {
    parameter = "value"
    form = Binding
    value = rings_n3_a_value_v
}

rings_n3_a_value_v : Binding {
    expression = "count(parts.status, Built)"
    dependencies = ["parts.status"]
}

rings_n3_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "ok"
}

rings_n3_children : SlotFill {
    slot = "children"
    content = [rings_n3_text]
}

rings_n3_text : Body {
    form = TextRuns
    runs = rings_n3_runs
}

rings_n3_runs : TextRuns {
    runs = [rings_n3_r0]
}

rings_n3_r0 : Run {
    form = Literal
    literal = "Built"
}

rings_n4 : Body {
    form = Call
    call = rings_n4_call
}

rings_n4_call : Call {
    component = ui::kit::kitRingSlice
    arguments = [rings_n4_a_id, rings_n4_a_value]
    slots = [rings_n4_children]
}

rings_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "retired"
}

rings_n4_a_value : Argument {
    parameter = "value"
    form = Binding
    value = rings_n4_a_value_v
}

rings_n4_a_value_v : Binding {
    expression = "count(parts.status, Retired)"
    dependencies = ["parts.status"]
}

rings_n4_children : SlotFill {
    slot = "children"
    content = [rings_n4_text]
}

rings_n4_text : Body {
    form = TextRuns
    runs = rings_n4_runs
}

rings_n4_runs : TextRuns {
    runs = [rings_n4_r0]
}

rings_n4_r0 : Run {
    form = Literal
    literal = "Retired"
}

rings_n5 : Body {
    form = Query
    query = rings_n5_query
}

rings_n5_query : Query {
    source = visitList
    as = "visits"
    body = rings_n6
    messages = [rings_n5_httpMessage, rings_n5_httpTextMessage, rings_n5_httpEmptyMessage, rings_n5_networkMessage, rings_n5_answerMessage, rings_n5_inputMessage]
}

rings_n5_httpMessage : MessageText {
    code = "http"
    text = rings_n5_httpMessage_text
}

rings_n5_httpMessage_text : TextRuns {
    runs = [rings_n5_httpMessage_text_r0]
}

rings_n5_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

rings_n5_httpTextMessage : MessageText {
    code = "httpText"
    text = rings_n5_httpTextMessage_text
}

rings_n5_httpTextMessage_text : TextRuns {
    runs = [rings_n5_httpTextMessage_text_r0]
}

rings_n5_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

rings_n5_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = rings_n5_httpEmptyMessage_text
}

rings_n5_httpEmptyMessage_text : TextRuns {
    runs = [rings_n5_httpEmptyMessage_text_r0]
}

rings_n5_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

rings_n5_networkMessage : MessageText {
    code = "network"
    text = rings_n5_networkMessage_text
}

rings_n5_networkMessage_text : TextRuns {
    runs = [rings_n5_networkMessage_text_r0]
}

rings_n5_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

rings_n5_answerMessage : MessageText {
    code = "answer"
    text = rings_n5_answerMessage_text
}

rings_n5_answerMessage_text : TextRuns {
    runs = [rings_n5_answerMessage_text_r0]
}

rings_n5_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

rings_n5_inputMessage : MessageText {
    code = "input"
    text = rings_n5_inputMessage_text
}

rings_n5_inputMessage_text : TextRuns {
    runs = [rings_n5_inputMessage_text_r0]
}

rings_n5_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

rings_n6 : Body {
    form = Call
    call = rings_n6_call
}

rings_n6_call : Call {
    component = ui::kit::kitRingChart
    arguments = [rings_n6_a_id, rings_n6_a_label]
    slots = [rings_n6_children]
}

rings_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "visits"
}

rings_n6_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "visits"
}

rings_n6_children : SlotFill {
    slot = "children"
    content = [rings_n7]
}

rings_n7 : Body {
    form = Repeat
    repeat = rings_n7_repeat
}

rings_n7_repeat : Repeat {
    collection = rings_n7_of
    item = "v"
    key = rings_n8_key
    body = rings_n8
}

rings_n7_of : Binding {
    expression = "visits.data"
    resultType = "List"
    dependencies = ["visits.data"]
}

rings_n8_key : Binding {
    expression = "v.result"
    dependencies = ["v.result"]
}

rings_n8 : Body {
    form = Call
    call = rings_n8_call
}

rings_n8_call : Call {
    component = ui::kit::kitRingSlice
    arguments = [rings_n8_a_id, rings_n8_a_value, rings_n8_a_tone, rings_n8_a_tones]
    slots = [rings_n8_children]
}

rings_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

rings_n8_a_value : Argument {
    parameter = "value"
    form = Binding
    value = rings_n8_a_value_v
}

rings_n8_a_value_v : Binding {
    expression = "v.visits"
    dependencies = ["v.visits"]
}

rings_n8_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = rings_n8_a_tone_v
}

rings_n8_a_tone_v : Binding {
    expression = "v.result"
    dependencies = ["v.result"]
}

rings_n8_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "served=ok, refused=error, *=neutral"
}

rings_n8_children : SlotFill {
    slot = "children"
    content = [rings_n8_text]
}

rings_n8_text : Body {
    form = TextRuns
    runs = rings_n8_runs
}

rings_n8_runs : TextRuns {
    runs = [rings_n8_r0]
}

rings_n8_r0 : Run {
    form = Binding
    binding = rings_n8_r0_v
}

rings_n8_r0_v : Binding {
    expression = "v.result"
    dependencies = ["v.result"]
}
