spec 0.1

package editor

use ui::{Appearance, Argument, Binding, Body, Call, Choose, Component, Element, EventBinding, MessageText, Parameter, Query, Repeat, Run, Semantics, SlotFill, TextRuns}

# A source, its caption and its notes, saved together by a form to _/editor/source, beside a code view of the source, all from the check read from _/editor/check in the shapes studio answers - the source's path, text and lines of runs with spec's highlight classes, and spec's diagnostics with their places - which the source's editor and the view draw where they name the source's file; the notes' markers are of ui::Marker. The source's editor and the caption take their first text from the data and the verdict its first option, and each keeps what the person did. A button beside the form holds the source or lets it go, and shows which. A second form finds a word in the source and sends itself as the person changes it - the part it looks in is a list that opens, whose parts come from the data. Tab indents in the source and moves on from the notes.
editor : Component {
    symbol = "Editor"
    parameters = [editor_p_title]
    body = editor_n0
}

editor_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

editor_n0 : Body {
    form = Call
    call = editor_n0_call
}

editor_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [editor_n0_a_id]
    slots = [editor_n0_children]
}

editor_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "editor"
}

editor_n0_children : SlotFill {
    slot = "children"
    content = [editor_n1, editor_n2]
}

editor_n1 : Body {
    form = Call
    call = editor_n1_call
}

editor_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [editor_n1_a_id]
    slots = [editor_n1_children]
}

editor_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

editor_n1_children : SlotFill {
    slot = "children"
    content = [editor_n1_text]
}

editor_n1_text : Body {
    form = TextRuns
    runs = editor_n1_runs
}

editor_n1_runs : TextRuns {
    runs = [editor_n1_r0]
}

editor_n1_r0 : Run {
    form = Binding
    binding = editor_n1_r0_v
}

editor_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

editor_n2 : Body {
    form = Query
    query = editor_n2_query
}

editor_n2_query : Query {
    source = editorCheck
    as = "check"
    body = editor_n3
    messages = [editor_n2_httpMessage, editor_n2_httpTextMessage, editor_n2_httpEmptyMessage, editor_n2_networkMessage, editor_n2_answerMessage, editor_n2_inputMessage]
}

editor_n2_httpMessage : MessageText {
    code = "http"
    text = editor_n2_httpMessage_text
}

editor_n2_httpMessage_text : TextRuns {
    runs = [editor_n2_httpMessage_text_r0]
}

editor_n2_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

editor_n2_httpTextMessage : MessageText {
    code = "httpText"
    text = editor_n2_httpTextMessage_text
}

editor_n2_httpTextMessage_text : TextRuns {
    runs = [editor_n2_httpTextMessage_text_r0]
}

editor_n2_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

editor_n2_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = editor_n2_httpEmptyMessage_text
}

editor_n2_httpEmptyMessage_text : TextRuns {
    runs = [editor_n2_httpEmptyMessage_text_r0]
}

editor_n2_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

editor_n2_networkMessage : MessageText {
    code = "network"
    text = editor_n2_networkMessage_text
}

editor_n2_networkMessage_text : TextRuns {
    runs = [editor_n2_networkMessage_text_r0]
}

editor_n2_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

editor_n2_answerMessage : MessageText {
    code = "answer"
    text = editor_n2_answerMessage_text
}

editor_n2_answerMessage_text : TextRuns {
    runs = [editor_n2_answerMessage_text_r0]
}

editor_n2_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

editor_n2_inputMessage : MessageText {
    code = "input"
    text = editor_n2_inputMessage_text
}

editor_n2_inputMessage_text : TextRuns {
    runs = [editor_n2_inputMessage_text_r0]
}

editor_n2_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

editor_n3 : Body {
    form = Call
    call = editor_n3_call
}

editor_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [editor_n3_a_id]
    slots = [editor_n3_children]
}

editor_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

editor_n3_children : SlotFill {
    slot = "children"
    content = [editor_n4, editor_n6, editor_n20, editor_n33, editor_n34, editor_n35]
}

editor_n4 : Body {
    form = Choose
    choose = editor_n4_choose
}

editor_n4_choose : Choose {
    predicate = editor_n4_test
    thenBody = editor_n5
}

editor_n4_test : Binding {
    expression = "check.phase == Failed"
    resultType = "Bool"
    dependencies = ["check.phase"]
}

editor_n5 : Body {
    form = Call
    call = editor_n5_call
}

editor_n5_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [editor_n5_a_id]
    slots = [editor_n5_children]
}

editor_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "check-error"
}

editor_n5_children : SlotFill {
    slot = "children"
    content = [editor_n5_text]
}

editor_n5_text : Body {
    form = TextRuns
    runs = editor_n5_runs
}

editor_n5_runs : TextRuns {
    runs = [editor_n5_r0, editor_n5_r1]
}

editor_n5_r0 : Run {
    form = Literal
    literal = "Could not read the check: "
}

editor_n5_r1 : Run {
    form = Binding
    binding = editor_n5_r1_v
}

editor_n5_r1_v : Binding {
    expression = "check.error"
    dependencies = ["check.error"]
}

editor_n6 : Body {
    form = Element
    element = editor_n6_el
}

editor_n6_el : Element {
    id = "form"
    kind = Column
    as = "form"
    appearance = editor_n6_app
    semantics = editor_n6_sem
    events = [editor_n6_submit]
    children = [editor_n7, editor_n8, editor_n9, editor_n10, editor_n11, editor_n14, editor_n15]
}

editor_n6_app : Appearance {
    variant = editor_n6_variant
}

editor_n6_variant : TextRuns {
    runs = [editor_n6_variant_r0]
}

editor_n6_variant_r0 : Run {
    form = Literal
    literal = "kit-form"
}

editor_n6_sem : Semantics {
    role = Group
    control = Form
    label = editor_n6_label
    messages = [editor_n6_httpMessage, editor_n6_httpTextMessage, editor_n6_httpEmptyMessage, editor_n6_networkMessage, editor_n6_answerMessage, editor_n6_inputMessage, editor_n6_timeoutMessage, editor_n6_unknownMessage, editor_n6_repeatedMessage]
}

editor_n6_httpMessage : MessageText {
    code = "http"
    text = editor_n6_httpMessage_text
}

editor_n6_httpMessage_text : TextRuns {
    runs = [editor_n6_httpMessage_text_r0]
}

editor_n6_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

editor_n6_httpTextMessage : MessageText {
    code = "httpText"
    text = editor_n6_httpTextMessage_text
}

editor_n6_httpTextMessage_text : TextRuns {
    runs = [editor_n6_httpTextMessage_text_r0]
}

editor_n6_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

editor_n6_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = editor_n6_httpEmptyMessage_text
}

editor_n6_httpEmptyMessage_text : TextRuns {
    runs = [editor_n6_httpEmptyMessage_text_r0]
}

editor_n6_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

editor_n6_networkMessage : MessageText {
    code = "network"
    text = editor_n6_networkMessage_text
}

editor_n6_networkMessage_text : TextRuns {
    runs = [editor_n6_networkMessage_text_r0]
}

editor_n6_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

editor_n6_answerMessage : MessageText {
    code = "answer"
    text = editor_n6_answerMessage_text
}

editor_n6_answerMessage_text : TextRuns {
    runs = [editor_n6_answerMessage_text_r0]
}

editor_n6_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

editor_n6_inputMessage : MessageText {
    code = "input"
    text = editor_n6_inputMessage_text
}

editor_n6_inputMessage_text : TextRuns {
    runs = [editor_n6_inputMessage_text_r0]
}

editor_n6_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

editor_n6_timeoutMessage : MessageText {
    code = "timeout"
    text = editor_n6_timeoutMessage_text
}

editor_n6_timeoutMessage_text : TextRuns {
    runs = [editor_n6_timeoutMessage_text_r0]
}

editor_n6_timeoutMessage_text_r0 : Run {
    form = Literal
    literal = "no answer; the outcome is unknown"
}

editor_n6_unknownMessage : MessageText {
    code = "unknown"
    text = editor_n6_unknownMessage_text
}

editor_n6_unknownMessage_text : TextRuns {
    runs = [editor_n6_unknownMessage_text_r0]
}

editor_n6_unknownMessage_text_r0 : Run {
    form = Literal
    literal = "It is not known whether the request took effect; check the state before you send it again"
}

editor_n6_repeatedMessage : MessageText {
    code = "repeated"
    text = editor_n6_repeatedMessage_text
}

editor_n6_repeatedMessage_text : TextRuns {
    runs = [editor_n6_repeatedMessage_text_r0]
}

editor_n6_repeatedMessage_text_r0 : Run {
    form = Literal
    literal = "The request from before was answered"
}

editor_n6_label : TextRuns {
    runs = [editor_n6_label_r0]
}

editor_n6_label_r0 : Run {
    form = Literal
    literal = "Source and notes"
}

editor_n6_submit : EventBinding {
    event = Submit
    action = saveSource
    arguments = [editor_n6_x_args]
    concurrency = Exclusive
}

editor_n6_x_args : Argument {
    parameter = "args"
    form = Binding
    value = editor_n6_x_args_v
}

editor_n6_x_args_v : Binding {
    expression = "form.draft"
    dependencies = ["form.draft"]
}

editor_n7 : Body {
    form = Call
    call = editor_n7_call
}

editor_n7_call : Call {
    component = ui::kit::kitTextField
    arguments = [editor_n7_a_id, editor_n7_a_name, editor_n7_a_label, editor_n7_a_required, editor_n7_a_initial]
    slots = [editor_n7_children]
}

editor_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

editor_n7_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "caption"
}

editor_n7_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Caption"
}

editor_n7_a_required : Argument {
    parameter = "required"
    form = Binding
    value = editor_n7_a_required_v
}

editor_n7_a_required_v : Binding {
    expression = "false"
}

editor_n7_a_initial : Argument {
    parameter = "initial"
    form = Binding
    value = editor_n7_a_initial_v
}

editor_n7_a_initial_v : Binding {
    expression = "check.data.caption"
    dependencies = ["check.data.caption"]
}

editor_n7_children : SlotFill {
    slot = "children"
    content = [editor_n7_text]
}

editor_n7_text : Body {
    form = TextRuns
    runs = editor_n7_runs
}

editor_n7_runs : TextRuns {
    runs = [editor_n7_r0]
}

editor_n7_r0 : Run {
    form = Literal
    literal = "A line that names the unit."
}

editor_n8 : Body {
    form = Call
    call = editor_n8_call
}

editor_n8_call : Call {
    component = ui::kit::kitCodeEditor
    arguments = [editor_n8_a_id, editor_n8_a_name, editor_n8_a_label, editor_n8_a_initial, editor_n8_a_lines, editor_n8_a_file, editor_n8_a_markers, editor_n8_a_tabIndents]
    slots = [editor_n8_children]
}

editor_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "source"
}

editor_n8_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "source"
}

editor_n8_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Source"
}

editor_n8_a_initial : Argument {
    parameter = "initial"
    form = Binding
    value = editor_n8_a_initial_v
}

editor_n8_a_initial_v : Binding {
    expression = "check.data.source.text"
    dependencies = ["check.data.source.text"]
}

editor_n8_a_lines : Argument {
    parameter = "lines"
    form = Binding
    value = editor_n8_a_lines_v
}

editor_n8_a_lines_v : Binding {
    expression = "check.data.source.lines"
    dependencies = ["check.data.source.lines"]
}

editor_n8_a_file : Argument {
    parameter = "file"
    form = Binding
    value = editor_n8_a_file_v
}

editor_n8_a_file_v : Binding {
    expression = "check.data.source.path"
    dependencies = ["check.data.source.path"]
}

editor_n8_a_markers : Argument {
    parameter = "markers"
    form = Binding
    value = editor_n8_a_markers_v
}

editor_n8_a_markers_v : Binding {
    expression = "check.data.diagnostics"
    dependencies = ["check.data.diagnostics"]
}

editor_n8_a_tabIndents : Argument {
    parameter = "tabIndents"
    form = Binding
    value = editor_n8_a_tabIndents_v
}

editor_n8_a_tabIndents_v : Binding {
    expression = "true"
}

editor_n8_children : SlotFill {
    slot = "children"
    content = [editor_n8_text]
}

editor_n8_text : Body {
    form = TextRuns
    runs = editor_n8_runs
}

editor_n8_runs : TextRuns {
    runs = [editor_n8_r0]
}

editor_n8_r0 : Run {
    form = Literal
    literal = "The unit to check. Tab indents; press Escape, then Tab, to move on."
}

editor_n9 : Body {
    form = Call
    call = editor_n9_call
}

editor_n9_call : Call {
    component = ui::kit::kitCodeEditor
    arguments = [editor_n9_a_id, editor_n9_a_name, editor_n9_a_label, editor_n9_a_markers, editor_n9_a_tabIndents]
    slots = [editor_n9_children]
}

editor_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "notes"
}

editor_n9_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "notes"
}

editor_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Notes"
}

editor_n9_a_markers : Argument {
    parameter = "markers"
    form = Binding
    value = editor_n9_a_markers_v
}

editor_n9_a_markers_v : Binding {
    expression = "check.data.notes"
    dependencies = ["check.data.notes"]
}

editor_n9_a_tabIndents : Argument {
    parameter = "tabIndents"
    form = Binding
    value = editor_n9_a_tabIndents_v
}

editor_n9_a_tabIndents_v : Binding {
    expression = "false"
}

editor_n9_children : SlotFill {
    slot = "children"
    content = [editor_n9_text]
}

editor_n9_text : Body {
    form = TextRuns
    runs = editor_n9_runs
}

editor_n9_runs : TextRuns {
    runs = [editor_n9_r0]
}

editor_n9_r0 : Run {
    form = Literal
    literal = "Notes on the unit, checked for their wording."
}

editor_n10 : Body {
    form = Call
    call = editor_n10_call
}

editor_n10_call : Call {
    component = ui::kit::kitTextField
    arguments = [editor_n10_a_id, editor_n10_a_name, editor_n10_a_label, editor_n10_a_required, editor_n10_a_rows]
    slots = [editor_n10_children]
}

editor_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "remark"
}

editor_n10_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "remark"
}

editor_n10_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Remark"
}

editor_n10_a_required : Argument {
    parameter = "required"
    form = Binding
    value = editor_n10_a_required_v
}

editor_n10_a_required_v : Binding {
    expression = "false"
}

editor_n10_a_rows : Argument {
    parameter = "rows"
    form = Binding
    value = editor_n10_a_rows_v
}

editor_n10_a_rows_v : Binding {
    expression = "3"
}

editor_n10_children : SlotFill {
    slot = "children"
    content = [editor_n10_text]
}

editor_n10_text : Body {
    form = TextRuns
    runs = editor_n10_runs
}

editor_n10_runs : TextRuns {
    runs = [editor_n10_r0]
}

editor_n10_r0 : Run {
    form = Literal
    literal = "What to look at, in as many lines as it takes."
}

editor_n11 : Body {
    form = Call
    call = editor_n11_call
}

editor_n11_call : Call {
    component = ui::kit::kitChoice
    arguments = [editor_n11_a_id, editor_n11_a_name, editor_n11_a_label, editor_n11_a_initial]
    slots = [editor_n11_children]
}

editor_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "verdict"
}

editor_n11_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "verdict"
}

editor_n11_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Verdict"
}

editor_n11_a_initial : Argument {
    parameter = "initial"
    form = Binding
    value = editor_n11_a_initial_v
}

editor_n11_a_initial_v : Binding {
    expression = "check.data.verdict"
    dependencies = ["check.data.verdict"]
}

editor_n11_children : SlotFill {
    slot = "children"
    content = [editor_n12, editor_n13]
}

editor_n12 : Body {
    form = Call
    call = editor_n12_call
}

editor_n12_call : Call {
    component = ui::kit::kitOption
    arguments = [editor_n12_a_id, editor_n12_a_value]
    slots = [editor_n12_children]
}

editor_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "passes"
}

editor_n12_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "passes"
}

editor_n12_children : SlotFill {
    slot = "children"
    content = [editor_n12_text]
}

editor_n12_text : Body {
    form = TextRuns
    runs = editor_n12_runs
}

editor_n12_runs : TextRuns {
    runs = [editor_n12_r0]
}

editor_n12_r0 : Run {
    form = Literal
    literal = "Passes"
}

editor_n13 : Body {
    form = Call
    call = editor_n13_call
}

editor_n13_call : Call {
    component = ui::kit::kitOption
    arguments = [editor_n13_a_id, editor_n13_a_value]
    slots = [editor_n13_children]
}

editor_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "back"
}

editor_n13_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "back"
}

editor_n13_children : SlotFill {
    slot = "children"
    content = [editor_n13_text]
}

editor_n13_text : Body {
    form = TextRuns
    runs = editor_n13_runs
}

editor_n13_runs : TextRuns {
    runs = [editor_n13_r0]
}

editor_n13_r0 : Run {
    form = Literal
    literal = "Goes back"
}

editor_n14 : Body {
    form = Call
    call = editor_n14_call
}

editor_n14_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [editor_n14_a_id]
    slots = [editor_n14_children]
}

editor_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "save"
}

editor_n14_children : SlotFill {
    slot = "children"
    content = [editor_n14_text]
}

editor_n14_text : Body {
    form = TextRuns
    runs = editor_n14_runs
}

editor_n14_runs : TextRuns {
    runs = [editor_n14_r0]
}

editor_n14_r0 : Run {
    form = Literal
    literal = "Save and check"
}

editor_n15 : Body {
    form = Call
    call = editor_n15_call
}

editor_n15_call : Call {
    component = ui::kit::kitStack
    arguments = [editor_n15_a_id]
    slots = [editor_n15_children]
}

editor_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "answer"
}

editor_n15_children : SlotFill {
    slot = "children"
    content = [editor_n16]
}

editor_n16 : Body {
    form = Choose
    choose = editor_n16_choose
}

editor_n16_choose : Choose {
    predicate = editor_n16_test
    thenBody = editor_n17
}

editor_n16_test : Binding {
    expression = "form.phase == Failed"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

editor_n17 : Body {
    form = Choose
    choose = editor_n17_choose
}

editor_n17_choose : Choose {
    predicate = editor_n17_test
    thenBody = editor_n18
    elseBody = editor_n19
}

editor_n17_test : Binding {
    expression = "form.note != \"\""
    resultType = "Bool"
    dependencies = ["form.note"]
}

editor_n18 : Body {
    form = Call
    call = editor_n18_call
}

editor_n18_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [editor_n18_a_id]
    slots = [editor_n18_children]
}

editor_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unknown"
}

editor_n18_children : SlotFill {
    slot = "children"
    content = [editor_n18_text]
}

editor_n18_text : Body {
    form = TextRuns
    runs = editor_n18_runs
}

editor_n18_runs : TextRuns {
    runs = [editor_n18_r0, editor_n18_r1, editor_n18_r2, editor_n18_r3]
}

editor_n18_r0 : Run {
    form = Binding
    binding = editor_n18_r0_v
}

editor_n18_r0_v : Binding {
    expression = "form.note"
    dependencies = ["form.note"]
}

editor_n18_r1 : Run {
    form = Literal
    literal = " ("
}

editor_n18_r2 : Run {
    form = Binding
    binding = editor_n18_r2_v
}

editor_n18_r2_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

editor_n18_r3 : Run {
    form = Literal
    literal = ")"
}

editor_n19 : Body {
    form = Call
    call = editor_n19_call
}

editor_n19_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [editor_n19_a_id]
    slots = [editor_n19_children]
}

editor_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
}

editor_n19_children : SlotFill {
    slot = "children"
    content = [editor_n19_text]
}

editor_n19_text : Body {
    form = TextRuns
    runs = editor_n19_runs
}

editor_n19_runs : TextRuns {
    runs = [editor_n19_r0, editor_n19_r1]
}

editor_n19_r0 : Run {
    form = Literal
    literal = "Could not save: "
}

editor_n19_r1 : Run {
    form = Binding
    binding = editor_n19_r1_v
}

editor_n19_r1_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

editor_n20 : Body {
    form = Element
    element = editor_n20_el
}

editor_n20_el : Element {
    id = "find"
    kind = Column
    as = "find"
    appearance = editor_n20_app
    semantics = editor_n20_sem
    events = [editor_n20_change]
    children = [editor_n21, editor_n22, editor_n26, editor_n28]
}

editor_n20_app : Appearance {
    variant = editor_n20_variant
}

editor_n20_variant : TextRuns {
    runs = [editor_n20_variant_r0]
}

editor_n20_variant_r0 : Run {
    form = Literal
    literal = "kit-form"
}

editor_n20_sem : Semantics {
    role = Group
    control = Form
    label = editor_n20_label
    messages = [editor_n20_httpMessage, editor_n20_httpTextMessage, editor_n20_httpEmptyMessage, editor_n20_networkMessage, editor_n20_answerMessage, editor_n20_inputMessage, editor_n20_timeoutMessage, editor_n20_unknownMessage, editor_n20_repeatedMessage]
}

editor_n20_httpMessage : MessageText {
    code = "http"
    text = editor_n20_httpMessage_text
}

editor_n20_httpMessage_text : TextRuns {
    runs = [editor_n20_httpMessage_text_r0]
}

editor_n20_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

editor_n20_httpTextMessage : MessageText {
    code = "httpText"
    text = editor_n20_httpTextMessage_text
}

editor_n20_httpTextMessage_text : TextRuns {
    runs = [editor_n20_httpTextMessage_text_r0]
}

editor_n20_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

editor_n20_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = editor_n20_httpEmptyMessage_text
}

editor_n20_httpEmptyMessage_text : TextRuns {
    runs = [editor_n20_httpEmptyMessage_text_r0]
}

editor_n20_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

editor_n20_networkMessage : MessageText {
    code = "network"
    text = editor_n20_networkMessage_text
}

editor_n20_networkMessage_text : TextRuns {
    runs = [editor_n20_networkMessage_text_r0]
}

editor_n20_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

editor_n20_answerMessage : MessageText {
    code = "answer"
    text = editor_n20_answerMessage_text
}

editor_n20_answerMessage_text : TextRuns {
    runs = [editor_n20_answerMessage_text_r0]
}

editor_n20_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

editor_n20_inputMessage : MessageText {
    code = "input"
    text = editor_n20_inputMessage_text
}

editor_n20_inputMessage_text : TextRuns {
    runs = [editor_n20_inputMessage_text_r0]
}

editor_n20_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

editor_n20_timeoutMessage : MessageText {
    code = "timeout"
    text = editor_n20_timeoutMessage_text
}

editor_n20_timeoutMessage_text : TextRuns {
    runs = [editor_n20_timeoutMessage_text_r0]
}

editor_n20_timeoutMessage_text_r0 : Run {
    form = Literal
    literal = "no answer; the outcome is unknown"
}

editor_n20_unknownMessage : MessageText {
    code = "unknown"
    text = editor_n20_unknownMessage_text
}

editor_n20_unknownMessage_text : TextRuns {
    runs = [editor_n20_unknownMessage_text_r0]
}

editor_n20_unknownMessage_text_r0 : Run {
    form = Literal
    literal = "It is not known whether the request took effect; check the state before you send it again"
}

editor_n20_repeatedMessage : MessageText {
    code = "repeated"
    text = editor_n20_repeatedMessage_text
}

editor_n20_repeatedMessage_text : TextRuns {
    runs = [editor_n20_repeatedMessage_text_r0]
}

editor_n20_repeatedMessage_text_r0 : Run {
    form = Literal
    literal = "The request from before was answered"
}

editor_n20_label : TextRuns {
    runs = [editor_n20_label_r0]
}

editor_n20_label_r0 : Run {
    form = Literal
    literal = "Find"
}

editor_n20_change : EventBinding {
    event = Change
    action = findWord
    arguments = [editor_n20_x_args]
    concurrency = Exclusive
}

editor_n20_x_args : Argument {
    parameter = "args"
    form = Binding
    value = editor_n20_x_args_v
}

editor_n20_x_args_v : Binding {
    expression = "find.draft"
    dependencies = ["find.draft"]
}

editor_n21 : Body {
    form = Call
    call = editor_n21_call
}

editor_n21_call : Call {
    component = ui::kit::kitTextField
    arguments = [editor_n21_a_id, editor_n21_a_name, editor_n21_a_label, editor_n21_a_required]
    slots = [editor_n21_children]
}

editor_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "word"
}

editor_n21_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "word"
}

editor_n21_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Word"
}

editor_n21_a_required : Argument {
    parameter = "required"
    form = Binding
    value = editor_n21_a_required_v
}

editor_n21_a_required_v : Binding {
    expression = "false"
}

editor_n21_children : SlotFill {
    slot = "children"
    content = [editor_n21_text]
}

editor_n21_text : Body {
    form = TextRuns
    runs = editor_n21_runs
}

editor_n21_runs : TextRuns {
    runs = [editor_n21_r0]
}

editor_n21_r0 : Run {
    form = Literal
    literal = "The word to find; the answer follows as you type."
}

editor_n22 : Body {
    form = Call
    call = editor_n22_call
}

editor_n22_call : Call {
    component = ui::kit::kitChoice
    arguments = [editor_n22_a_id, editor_n22_a_name, editor_n22_a_label, editor_n22_a_rows, editor_n22_a_initial]
    slots = [editor_n22_children]
}

editor_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "part"
}

editor_n22_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "part"
}

editor_n22_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Look in"
}

editor_n22_a_rows : Argument {
    parameter = "rows"
    form = Binding
    value = editor_n22_a_rows_v
}

editor_n22_a_rows_v : Binding {
    expression = "1"
}

editor_n22_a_initial : Argument {
    parameter = "initial"
    form = Binding
    value = editor_n22_a_initial_v
}

editor_n22_a_initial_v : Binding {
    expression = "check.data.part"
    dependencies = ["check.data.part"]
}

editor_n22_children : SlotFill {
    slot = "children"
    content = [editor_n23, editor_n24]
}

editor_n23 : Body {
    form = Call
    call = editor_n23_call
}

editor_n23_call : Call {
    component = ui::kit::kitOption
    arguments = [editor_n23_a_id, editor_n23_a_value]
    slots = [editor_n23_children]
}

editor_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "all"
}

editor_n23_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "all"
}

editor_n23_children : SlotFill {
    slot = "children"
    content = [editor_n23_text]
}

editor_n23_text : Body {
    form = TextRuns
    runs = editor_n23_runs
}

editor_n23_runs : TextRuns {
    runs = [editor_n23_r0]
}

editor_n23_r0 : Run {
    form = Literal
    literal = "The whole source"
}

editor_n24 : Body {
    form = Repeat
    repeat = editor_n24_repeat
}

editor_n24_repeat : Repeat {
    collection = editor_n24_of
    item = "part"
    key = editor_key_z
    body = editor_n25
}

editor_n24_of : Binding {
    expression = "check.data.parts"
    resultType = "List"
    dependencies = ["check.data.parts"]
}

editor_key_z : Binding {
    expression = "part.name"
    dependencies = ["part.name"]
}

editor_n25 : Body {
    form = Call
    call = editor_n25_call
}

editor_n25_call : Call {
    component = ui::kit::kitOption
    arguments = [editor_n25_a_id, editor_n25_a_value]
    slots = [editor_n25_children]
}

editor_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "part"
}

editor_n25_a_value : Argument {
    parameter = "value"
    form = Binding
    value = editor_n25_a_value_v
}

editor_n25_a_value_v : Binding {
    expression = "part.name"
    dependencies = ["part.name"]
}

editor_n25_children : SlotFill {
    slot = "children"
    content = [editor_n25_text]
}

editor_n25_text : Body {
    form = TextRuns
    runs = editor_n25_runs
}

editor_n25_runs : TextRuns {
    runs = [editor_n25_r0]
}

editor_n25_r0 : Run {
    form = Binding
    binding = editor_n25_r0_v
}

editor_n25_r0_v : Binding {
    expression = "part.title"
    dependencies = ["part.title"]
}

editor_n26 : Body {
    form = Call
    call = editor_n26_call
}

editor_n26_call : Call {
    component = ui::kit::kitOptionalField
    arguments = [editor_n26_a_id, editor_n26_a_name, editor_n26_a_label]
    slots = [editor_n26_children]
}

editor_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "most"
}

editor_n26_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "most"
}

editor_n26_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Only the first lines"
}

editor_n26_children : SlotFill {
    slot = "children"
    content = [editor_n27]
}

editor_n27 : Body {
    form = Call
    call = editor_n27_call
}

editor_n27_call : Call {
    component = ui::kit::kitNaturalField
    arguments = [editor_n27_a_id, editor_n27_a_name, editor_n27_a_label]
    slots = [editor_n27_children]
}

editor_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "count"
}

editor_n27_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "value"
}

editor_n27_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "How many"
}

editor_n27_children : SlotFill {
    slot = "children"
    content = [editor_n27_text]
}

editor_n27_text : Body {
    form = TextRuns
    runs = editor_n27_runs
}

editor_n27_runs : TextRuns {
    runs = [editor_n27_r0]
}

editor_n27_r0 : Run {
    form = Literal
    literal = "A number of lines."
}

editor_n28 : Body {
    form = Call
    call = editor_n28_call
}

editor_n28_call : Call {
    component = ui::kit::kitStack
    arguments = [editor_n28_a_id]
    slots = [editor_n28_children]
}

editor_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "found"
}

editor_n28_children : SlotFill {
    slot = "children"
    content = [editor_n29, editor_n31]
}

editor_n29 : Body {
    form = Choose
    choose = editor_n29_choose
}

editor_n29_choose : Choose {
    predicate = editor_n29_test
    thenBody = editor_n30
}

editor_n29_test : Binding {
    expression = "find.phase == Failed"
    resultType = "Bool"
    dependencies = ["find.phase"]
}

editor_n30 : Body {
    form = Call
    call = editor_n30_call
}

editor_n30_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [editor_n30_a_id]
    slots = [editor_n30_children]
}

editor_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
}

editor_n30_children : SlotFill {
    slot = "children"
    content = [editor_n30_text]
}

editor_n30_text : Body {
    form = TextRuns
    runs = editor_n30_runs
}

editor_n30_runs : TextRuns {
    runs = [editor_n30_r0, editor_n30_r1, editor_n30_r2, editor_n30_r3]
}

editor_n30_r0 : Run {
    form = Literal
    literal = "Could not find: "
}

editor_n30_r1 : Run {
    form = Binding
    binding = editor_n30_r1_v
}

editor_n30_r1_v : Binding {
    expression = "find.error"
    dependencies = ["find.error"]
}

editor_n30_r2 : Run {
    form = Literal
    literal = " "
}

editor_n30_r3 : Run {
    form = Binding
    binding = editor_n30_r3_v
}

editor_n30_r3_v : Binding {
    expression = "find.note"
    dependencies = ["find.note"]
}

editor_n31 : Body {
    form = Choose
    choose = editor_n31_choose
}

editor_n31_choose : Choose {
    predicate = editor_n31_test
    thenBody = editor_n32
}

editor_n31_test : Binding {
    expression = "find.phase == Answered"
    resultType = "Bool"
    dependencies = ["find.phase"]
}

editor_n32 : Body {
    form = Call
    call = editor_n32_call
}

editor_n32_call : Call {
    component = ui::kit::kitParagraph
    arguments = [editor_n32_a_id]
    slots = [editor_n32_children]
}

editor_n32_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lines"
}

editor_n32_children : SlotFill {
    slot = "children"
    content = [editor_n32_text]
}

editor_n32_text : Body {
    form = TextRuns
    runs = editor_n32_runs
}

editor_n32_runs : TextRuns {
    runs = [editor_n32_r0, editor_n32_r1, editor_n32_r2]
}

editor_n32_r0 : Run {
    form = Binding
    binding = editor_n32_r0_v
}

editor_n32_r0_v : Binding {
    expression = "find.answer.lines"
    dependencies = ["find.answer.lines"]
}

editor_n32_r1 : Run {
    form = Literal
    literal = " lines hold "
}

editor_n32_r2 : Run {
    form = Binding
    binding = editor_n32_r2_v
}

editor_n32_r2_v : Binding {
    expression = "find.answer.word"
    dependencies = ["find.answer.word"]
}

editor_n33 : Body {
    form = Call
    call = editor_n33_call
}

editor_n33_call : Call {
    component = ui::kit::kitActionButton
    arguments = [editor_n33_a_id, editor_n33_a_pressed]
    slots = [editor_n33_children]
    events = [editor_n33_press]
}

editor_n33_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "hold"
}

editor_n33_a_pressed : Argument {
    parameter = "pressed"
    form = Binding
    value = editor_n33_a_pressed_v
}

editor_n33_a_pressed_v : Binding {
    expression = "check.data.held"
    dependencies = ["check.data.held"]
}

editor_n33_press : EventBinding {
    event = Press
    action = holdSource
    concurrency = Exclusive
}

editor_n33_children : SlotFill {
    slot = "children"
    content = [editor_n33_text]
}

editor_n33_text : Body {
    form = TextRuns
    runs = editor_n33_runs
}

editor_n33_runs : TextRuns {
    runs = [editor_n33_r0]
}

editor_n33_r0 : Run {
    form = Literal
    literal = "Hold"
}

editor_n34 : Body {
    form = Call
    call = editor_n34_call
}

editor_n34_call : Call {
    component = ui::kit::kitCopyButton
    arguments = [editor_n34_a_id, editor_n34_a_value, editor_n34_a_label]
    slots = [editor_n34_children]
}

editor_n34_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "path"
}

editor_n34_a_value : Argument {
    parameter = "value"
    form = Binding
    value = editor_n34_a_value_v
}

editor_n34_a_value_v : Binding {
    expression = "check.data.source.path"
    dependencies = ["check.data.source.path"]
}

editor_n34_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Copy the path of the source"
}

editor_n34_children : SlotFill {
    slot = "children"
    content = [editor_n34_text]
}

editor_n34_text : Body {
    form = TextRuns
    runs = editor_n34_runs
}

editor_n34_runs : TextRuns {
    runs = [editor_n34_r0]
}

editor_n34_r0 : Run {
    form = Literal
    literal = "Copy the path"
}

editor_n35 : Body {
    form = Call
    call = editor_n35_call
}

editor_n35_call : Call {
    component = ui::kit::kitCodeView
    arguments = [editor_n35_a_id, editor_n35_a_label, editor_n35_a_lines, editor_n35_a_file, editor_n35_a_markers]
    slots = [editor_n35_children]
}

editor_n35_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "view"
}

editor_n35_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Checked source"
}

editor_n35_a_lines : Argument {
    parameter = "lines"
    form = Binding
    value = editor_n35_a_lines_v
}

editor_n35_a_lines_v : Binding {
    expression = "check.data.source.lines"
    dependencies = ["check.data.source.lines"]
}

editor_n35_a_file : Argument {
    parameter = "file"
    form = Binding
    value = editor_n35_a_file_v
}

editor_n35_a_file_v : Binding {
    expression = "check.data.source.path"
    dependencies = ["check.data.source.path"]
}

editor_n35_a_markers : Argument {
    parameter = "markers"
    form = Binding
    value = editor_n35_a_markers_v
}

editor_n35_a_markers_v : Binding {
    expression = "check.data.diagnostics"
    dependencies = ["check.data.diagnostics"]
}

editor_n35_children : SlotFill {
    slot = "children"
    content = [editor_n35_text]
}

editor_n35_text : Body {
    form = TextRuns
    runs = editor_n35_runs
}

editor_n35_runs : TextRuns {
    runs = [editor_n35_r0]
}

editor_n35_r0 : Run {
    form = Literal
    literal = "The source as the last check read it."
}
