spec 0.1

package tally

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# The parts of a machine; how many are built, for each part the parts it needs and the parts that need it, and the parts of a stock the page reads from its service, of which it shows the built ones alone.
tally : Component {
    symbol = "Tally"
    parameters = [tally_p_parts]
    body = tally_n0
}

tally_p_parts : Parameter {
    name = "parts"
    valueType = "List<atlas::Part>"
}

tally_n0 : Body {
    form = Call
    call = tally_n0_call
}

tally_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [tally_n0_a_id]
    slots = [tally_n0_children]
}

tally_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "tally"
}

tally_n0_children : SlotFill {
    slot = "children"
    content = [tally_n1, tally_n4, tally_n5, tally_n17]
}

tally_n1 : Body {
    form = Call
    call = tally_n1_call
}

tally_n1_call : Call {
    component = ui::kit::kitPageNav
    arguments = [tally_n1_a_id, tally_n1_a_label]
    slots = [tally_n1_children]
}

tally_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "pages"
}

tally_n1_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Pages"
}

tally_n1_children : SlotFill {
    slot = "children"
    content = [tally_n2, tally_n3]
}

tally_n2 : Body {
    form = Call
    call = tally_n2_call
}

tally_n2_call : Call {
    component = ui::kit::kitTextLink
    arguments = [tally_n2_a_id, tally_n2_a_href]
    slots = [tally_n2_children]
}

tally_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "here"
}

tally_n2_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "tally.html"
}

tally_n2_children : SlotFill {
    slot = "children"
    content = [tally_n2_text]
}

tally_n2_text : Body {
    form = TextRuns
    runs = tally_n2_runs
}

tally_n2_runs : TextRuns {
    runs = [tally_n2_r0]
}

tally_n2_r0 : Run {
    form = Literal
    literal = "Parts"
}

tally_n3 : Body {
    form = Call
    call = tally_n3_call
}

tally_n3_call : Call {
    component = ui::kit::kitTextLink
    arguments = [tally_n3_a_id, tally_n3_a_href]
    slots = [tally_n3_children]
}

tally_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stock"
}

tally_n3_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "tally.html#tally.stock"
}

tally_n3_children : SlotFill {
    slot = "children"
    content = [tally_n3_text]
}

tally_n3_text : Body {
    form = TextRuns
    runs = tally_n3_runs
}

tally_n3_runs : TextRuns {
    runs = [tally_n3_r0]
}

tally_n3_r0 : Run {
    form = Literal
    literal = "Stock"
}

tally_n4 : Body {
    form = Call
    call = tally_n4_call
}

tally_n4_call : Call {
    component = ui::kit::kitParagraph
    arguments = [tally_n4_a_id]
    slots = [tally_n4_children]
}

tally_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "built"
}

tally_n4_children : SlotFill {
    slot = "children"
    content = [tally_n4_text]
}

tally_n4_text : Body {
    form = TextRuns
    runs = tally_n4_runs
}

tally_n4_runs : TextRuns {
    runs = [tally_n4_r0, tally_n4_r1, tally_n4_r2, tally_n4_r3]
}

tally_n4_r0 : Run {
    form = Binding
    binding = tally_n4_r0_v
}

tally_n4_r0_v : Binding {
    expression = "count(parts.status, Built)"
    dependencies = ["parts.status"]
}

tally_n4_r1 : Run {
    form = Literal
    literal = " of "
}

tally_n4_r2 : Run {
    form = Binding
    binding = tally_n4_r2_v
}

tally_n4_r2_v : Binding {
    expression = "count(parts)"
    dependencies = ["parts"]
}

tally_n4_r3 : Run {
    form = Literal
    literal = " built"
}

tally_n5 : Body {
    form = Repeat
    repeat = tally_n5_repeat
}

tally_n5_repeat : Repeat {
    collection = tally_n5_of
    item = "p"
    key = tally_n6_key
    body = tally_n6
}

tally_n5_of : Binding {
    expression = "parts"
    resultType = "List"
    dependencies = ["parts"]
}

tally_n6_key : Binding {
    expression = "p.id"
    dependencies = ["p.id"]
}

tally_n6 : Body {
    form = Call
    call = tally_n6_call
}

tally_n6_call : Call {
    component = ui::kit::kitPanel
    arguments = [tally_n6_a_id]
    slots = [tally_n6_children]
}

tally_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "part"
}

tally_n6_children : SlotFill {
    slot = "children"
    content = [tally_n7, tally_n10, tally_n13]
}

tally_n7 : Body {
    form = Call
    call = tally_n7_call
}

tally_n7_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [tally_n7_a_id]
    slots = [tally_n7_children]
}

tally_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

tally_n7_children : SlotFill {
    slot = "children"
    content = [tally_n8, tally_n9]
}

tally_n8 : Body {
    form = Call
    call = tally_n8_call
}

tally_n8_call : Call {
    component = ui::kit::kitSubheading
    arguments = [tally_n8_a_id]
    slots = [tally_n8_children]
}

tally_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

tally_n8_children : SlotFill {
    slot = "children"
    content = [tally_n8_text]
}

tally_n8_text : Body {
    form = TextRuns
    runs = tally_n8_runs
}

tally_n8_runs : TextRuns {
    runs = [tally_n8_r0]
}

tally_n8_r0 : Run {
    form = Binding
    binding = tally_n8_r0_v
}

tally_n8_r0_v : Binding {
    expression = "p.name"
    dependencies = ["p.name"]
}

tally_n9 : Body {
    form = Call
    call = tally_n9_call
}

tally_n9_call : Call {
    component = ui::kit::kitParagraph
    arguments = [tally_n9_a_id]
    slots = [tally_n9_children]
}

tally_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "needed"
}

tally_n9_children : SlotFill {
    slot = "children"
    content = [tally_n9_text]
}

tally_n9_text : Body {
    form = TextRuns
    runs = tally_n9_runs
}

tally_n9_runs : TextRuns {
    runs = [tally_n9_r0, tally_n9_r1]
}

tally_n9_r0 : Run {
    form = Binding
    binding = tally_n9_r0_v
}

tally_n9_r0_v : Binding {
    expression = "count(parts.name, p.name)"
    dependencies = ["parts.name", "p.name"]
}

tally_n9_r1 : Run {
    form = Literal
    literal = " of this name"
}

tally_n10 : Body {
    form = Call
    call = tally_n10_call
}

tally_n10_call : Call {
    component = ui::kit::kitBulletList
    arguments = [tally_n10_a_id]
    slots = [tally_n10_children]
}

tally_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "needs"
}

tally_n10_children : SlotFill {
    slot = "children"
    content = [tally_n11]
}

tally_n11 : Body {
    form = Repeat
    repeat = tally_n11_repeat
}

tally_n11_repeat : Repeat {
    collection = tally_n11_of
    item = "n"
    key = tally_n12_key
    body = tally_n12
}

tally_n11_of : Binding {
    expression = "p.needs"
    resultType = "List"
    dependencies = ["p.needs"]
}

tally_n12_key : Binding {
    expression = "n.id"
    dependencies = ["n.id"]
}

tally_n12 : Body {
    form = Call
    call = tally_n12_call
}

tally_n12_call : Call {
    component = ui::kit::kitItem
    arguments = [tally_n12_a_id]
    slots = [tally_n12_children]
}

tally_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "need"
}

tally_n12_children : SlotFill {
    slot = "children"
    content = [tally_n12_text]
}

tally_n12_text : Body {
    form = TextRuns
    runs = tally_n12_runs
}

tally_n12_runs : TextRuns {
    runs = [tally_n12_r0]
}

tally_n12_r0 : Run {
    form = Binding
    binding = tally_n12_r0_v
}

tally_n12_r0_v : Binding {
    expression = "n.name"
    dependencies = ["n.name"]
}

tally_n13 : Body {
    form = Call
    call = tally_n13_call
}

tally_n13_call : Call {
    component = ui::kit::kitBulletList
    arguments = [tally_n13_a_id]
    slots = [tally_n13_children]
}

tally_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "users"
}

tally_n13_children : SlotFill {
    slot = "children"
    content = [tally_n14]
}

tally_n14 : Body {
    form = Repeat
    repeat = tally_n14_repeat
}

tally_n14_repeat : Repeat {
    collection = tally_n14_of
    item = "other"
    key = tally_n15_key
    body = tally_n15
}

tally_n14_of : Binding {
    expression = "parts"
    resultType = "List"
    dependencies = ["parts"]
}

tally_n15_key : Binding {
    expression = "other.id"
    dependencies = ["other.id"]
}

tally_n15 : Body {
    form = Choose
    choose = tally_n15_choose
}

tally_n15_choose : Choose {
    predicate = tally_n15_test
    thenBody = tally_n16
}

tally_n15_test : Binding {
    expression = "count(other.needs, p) > 0"
    resultType = "Bool"
    dependencies = ["other.needs", "p"]
}

tally_n16 : Body {
    form = Call
    call = tally_n16_call
}

tally_n16_call : Call {
    component = ui::kit::kitItem
    arguments = [tally_n16_a_id]
    slots = [tally_n16_children]
}

tally_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "user"
}

tally_n16_children : SlotFill {
    slot = "children"
    content = [tally_n16_text]
}

tally_n16_text : Body {
    form = TextRuns
    runs = tally_n16_runs
}

tally_n16_runs : TextRuns {
    runs = [tally_n16_r0]
}

tally_n16_r0 : Run {
    form = Binding
    binding = tally_n16_r0_v
}

tally_n16_r0_v : Binding {
    expression = "other.name"
    dependencies = ["other.name"]
}

tally_n17 : Body {
    form = Query
    query = tally_n17_query
}

tally_n17_query : Query {
    source = stockList
    as = "stock"
    body = tally_n18
    messages = [tally_n17_httpMessage, tally_n17_httpTextMessage, tally_n17_httpEmptyMessage, tally_n17_networkMessage, tally_n17_answerMessage, tally_n17_inputMessage]
}

tally_n17_httpMessage : MessageText {
    code = "http"
    text = tally_n17_httpMessage_text
}

tally_n17_httpMessage_text : TextRuns {
    runs = [tally_n17_httpMessage_text_r0]
}

tally_n17_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

tally_n17_httpTextMessage : MessageText {
    code = "httpText"
    text = tally_n17_httpTextMessage_text
}

tally_n17_httpTextMessage_text : TextRuns {
    runs = [tally_n17_httpTextMessage_text_r0]
}

tally_n17_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

tally_n17_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = tally_n17_httpEmptyMessage_text
}

tally_n17_httpEmptyMessage_text : TextRuns {
    runs = [tally_n17_httpEmptyMessage_text_r0]
}

tally_n17_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

tally_n17_networkMessage : MessageText {
    code = "network"
    text = tally_n17_networkMessage_text
}

tally_n17_networkMessage_text : TextRuns {
    runs = [tally_n17_networkMessage_text_r0]
}

tally_n17_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

tally_n17_answerMessage : MessageText {
    code = "answer"
    text = tally_n17_answerMessage_text
}

tally_n17_answerMessage_text : TextRuns {
    runs = [tally_n17_answerMessage_text_r0]
}

tally_n17_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

tally_n17_inputMessage : MessageText {
    code = "input"
    text = tally_n17_inputMessage_text
}

tally_n17_inputMessage_text : TextRuns {
    runs = [tally_n17_inputMessage_text_r0]
}

tally_n17_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

tally_n18 : Body {
    form = Call
    call = tally_n18_call
}

tally_n18_call : Call {
    component = ui::kit::kitPanel
    arguments = [tally_n18_a_id]
    slots = [tally_n18_children]
}

tally_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stock"
}

tally_n18_children : SlotFill {
    slot = "children"
    content = [tally_n19, tally_n20]
}

tally_n19 : Body {
    form = Call
    call = tally_n19_call
}

tally_n19_call : Call {
    component = ui::kit::kitParagraph
    arguments = [tally_n19_a_id]
    slots = [tally_n19_children]
}

tally_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "count"
}

tally_n19_children : SlotFill {
    slot = "children"
    content = [tally_n19_text]
}

tally_n19_text : Body {
    form = TextRuns
    runs = tally_n19_runs
}

tally_n19_runs : TextRuns {
    runs = [tally_n19_r0, tally_n19_r1, tally_n19_r2, tally_n19_r3]
}

tally_n19_r0 : Run {
    form = Binding
    binding = tally_n19_r0_v
}

tally_n19_r0_v : Binding {
    expression = "count(stock.data.status, Built)"
    dependencies = ["stock.data.status"]
}

tally_n19_r1 : Run {
    form = Literal
    literal = " of "
}

tally_n19_r2 : Run {
    form = Binding
    binding = tally_n19_r2_v
}

tally_n19_r2_v : Binding {
    expression = "count(stock.data)"
    dependencies = ["stock.data"]
}

tally_n19_r3 : Run {
    form = Literal
    literal = " built"
}

tally_n20 : Body {
    form = Call
    call = tally_n20_call
}

tally_n20_call : Call {
    component = ui::kit::kitBulletList
    arguments = [tally_n20_a_id]
    slots = [tally_n20_children]
}

tally_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "ready"
}

tally_n20_children : SlotFill {
    slot = "children"
    content = [tally_n21]
}

tally_n21 : Body {
    form = Repeat
    repeat = tally_n21_repeat
}

tally_n21_repeat : Repeat {
    collection = tally_n21_of
    item = "s"
    key = tally_n22_key
    body = tally_n22
}

tally_n21_of : Binding {
    expression = "stock.data"
    resultType = "List"
    dependencies = ["stock.data"]
}

tally_n22_key : Binding {
    expression = "s.name"
    dependencies = ["s.name"]
}

tally_n22 : Body {
    form = Choose
    choose = tally_n22_choose
}

tally_n22_choose : Choose {
    predicate = tally_n22_test
    thenBody = tally_n23
}

tally_n22_test : Binding {
    expression = "s.status == Built"
    resultType = "Bool"
    dependencies = ["s.status"]
}

tally_n23 : Body {
    form = Call
    call = tally_n23_call
}

tally_n23_call : Call {
    component = ui::kit::kitItem
    arguments = [tally_n23_a_id]
    slots = [tally_n23_children]
}

tally_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "ready"
}

tally_n23_children : SlotFill {
    slot = "children"
    content = [tally_n23_text]
}

tally_n23_text : Body {
    form = TextRuns
    runs = tally_n23_runs
}

tally_n23_runs : TextRuns {
    runs = [tally_n23_r0]
}

tally_n23_r0 : Run {
    form = Binding
    binding = tally_n23_r0_v
}

tally_n23_r0_v : Binding {
    expression = "s.name"
    dependencies = ["s.name"]
}
