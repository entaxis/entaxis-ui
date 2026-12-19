spec 0.1

package links

use ui::{Argument, Binding, Body, Call, Component, Element, Parameter, Repeat, Run, SlotFill, TextRuns}

# Links of an authored screen; to an anchor of the page, to another page of the site, to a file the build ships beside the pages and, in a table of the model's records, from each record's row to an external address that the page's argument gives whole.
links : Component {
    symbol = "Links"
    parameters = [links_p_issues, links_p_tracker]
    body = links_n0
}

links_p_issues : Parameter {
    name = "issues"
    valueType = "List<tracker::Issue>"
}

links_p_tracker : Parameter {
    name = "tracker"
    valueType = "Text"
    default = "https://example.org/issues"
}

links_n0 : Body {
    form = Call
    call = links_n0_call
}

links_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [links_n0_a_id]
    slots = [links_n0_children]
}

links_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "links"
}

links_n0_children : SlotFill {
    slot = "children"
    content = [links_n1, links_n2, links_n6]
}

links_n1 : Body {
    form = Call
    call = links_n1_call
}

links_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [links_n1_a_id]
    slots = [links_n1_children]
}

links_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

links_n1_children : SlotFill {
    slot = "children"
    content = [links_n1_text]
}

links_n1_text : Body {
    form = TextRuns
    runs = links_n1_runs
}

links_n1_runs : TextRuns {
    runs = [links_n1_r0]
}

links_n1_r0 : Run {
    form = Literal
    literal = "Links"
}

links_n2 : Body {
    form = Call
    call = links_n2_call
}

links_n2_call : Call {
    component = ui::kit::kitStack
    arguments = [links_n2_a_id]
    slots = [links_n2_children]
}

links_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "local"
}

links_n2_children : SlotFill {
    slot = "children"
    content = [links_n3, links_n4, links_n5]
}

links_n3 : Body {
    form = Call
    call = links_n3_call
}

links_n3_call : Call {
    component = ui::kit::kitTextLink
    arguments = [links_n3_a_id, links_n3_a_href]
    slots = [links_n3_children]
}

links_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "anchor"
}

links_n3_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "#links.issues"
}

links_n3_children : SlotFill {
    slot = "children"
    content = [links_n3_text]
}

links_n3_text : Body {
    form = TextRuns
    runs = links_n3_runs
}

links_n3_runs : TextRuns {
    runs = [links_n3_r0]
}

links_n3_r0 : Run {
    form = Literal
    literal = "The issues below"
}

links_n4 : Body {
    form = Call
    call = links_n4_call
}

links_n4_call : Call {
    component = ui::kit::kitTextLink
    arguments = [links_n4_a_id, links_n4_a_href]
    slots = [links_n4_children]
}

links_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "page"
}

links_n4_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "guide/about.html"
}

links_n4_children : SlotFill {
    slot = "children"
    content = [links_n4_text]
}

links_n4_text : Body {
    form = TextRuns
    runs = links_n4_runs
}

links_n4_runs : TextRuns {
    runs = [links_n4_r0]
}

links_n4_r0 : Run {
    form = Literal
    literal = "About this page"
}

links_n5 : Body {
    form = Call
    call = links_n5_call
}

links_n5_call : Call {
    component = ui::kit::kitTextLink
    arguments = [links_n5_a_id, links_n5_a_href]
    slots = [links_n5_children]
}

links_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "file"
}

links_n5_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "files/issues.csv"
}

links_n5_children : SlotFill {
    slot = "children"
    content = [links_n5_text]
}

links_n5_text : Body {
    form = TextRuns
    runs = links_n5_runs
}

links_n5_runs : TextRuns {
    runs = [links_n5_r0]
}

links_n5_r0 : Run {
    form = Literal
    literal = "The issues as a file"
}

links_n6 : Body {
    form = Call
    call = links_n6_call
}

links_n6_call : Call {
    component = ui::kit::kitDataTable
    arguments = [links_n6_a_id]
    slots = [links_n6_children]
}

links_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "issues"
}

links_n6_children : SlotFill {
    slot = "children"
    content = [links_n7, links_n8, links_n11]
}

links_n7 : Body {
    form = Call
    call = links_n7_call
}

links_n7_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [links_n7_a_id]
    slots = [links_n7_children]
}

links_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

links_n7_children : SlotFill {
    slot = "children"
    content = [links_n7_text]
}

links_n7_text : Body {
    form = TextRuns
    runs = links_n7_runs
}

links_n7_runs : TextRuns {
    runs = [links_n7_r0]
}

links_n7_r0 : Run {
    form = Literal
    literal = "Issues"
}

links_n8 : Body {
    form = Element
    element = links_n8_el
}

links_n8_el : Element {
    id = "head"
    kind = TableRow
    children = [links_n9, links_n10]
}

links_n9 : Body {
    form = Call
    call = links_n9_call
}

links_n9_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [links_n9_a_id]
    slots = [links_n9_children]
}

links_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "id"
}

links_n9_children : SlotFill {
    slot = "children"
    content = [links_n9_text]
}

links_n9_text : Body {
    form = TextRuns
    runs = links_n9_runs
}

links_n9_runs : TextRuns {
    runs = [links_n9_r0]
}

links_n9_r0 : Run {
    form = Literal
    literal = "Issue"
}

links_n10 : Body {
    form = Call
    call = links_n10_call
}

links_n10_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [links_n10_a_id]
    slots = [links_n10_children]
}

links_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

links_n10_children : SlotFill {
    slot = "children"
    content = [links_n10_text]
}

links_n10_text : Body {
    form = TextRuns
    runs = links_n10_runs
}

links_n10_runs : TextRuns {
    runs = [links_n10_r0]
}

links_n10_r0 : Run {
    form = Literal
    literal = "Title"
}

links_n11 : Body {
    form = Repeat
    repeat = links_n11_repeat
}

links_n11_repeat : Repeat {
    collection = links_n11_of
    item = "i"
    key = links_n12_key
    body = links_n12
}

links_n11_of : Binding {
    expression = "issues"
    resultType = "List"
    dependencies = ["issues"]
}

links_n12_key : Binding {
    expression = "i.id"
    dependencies = ["i.id"]
}

links_n12 : Body {
    form = Element
    element = links_n12_el
}

links_n12_el : Element {
    id = "issue"
    kind = TableRow
    children = [links_n13, links_n14]
}

links_n13 : Body {
    form = Call
    call = links_n13_call
}

links_n13_call : Call {
    component = ui::kit::kitTableCell
    arguments = [links_n13_a_id]
    slots = [links_n13_children]
}

links_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "id"
}

links_n13_children : SlotFill {
    slot = "children"
    content = [links_n13_text]
}

links_n13_text : Body {
    form = TextRuns
    runs = links_n13_runs
}

links_n13_runs : TextRuns {
    runs = [links_n13_r0]
}

links_n13_r0 : Run {
    form = Binding
    binding = links_n13_r0_v
}

links_n13_r0_v : Binding {
    expression = "i.id"
    dependencies = ["i.id"]
}

links_n14 : Body {
    form = Call
    call = links_n14_call
}

links_n14_call : Call {
    component = ui::kit::kitTableCell
    arguments = [links_n14_a_id]
    slots = [links_n14_children]
}

links_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

links_n14_children : SlotFill {
    slot = "children"
    content = [links_n15]
}

links_n15 : Body {
    form = Call
    call = links_n15_call
}

links_n15_call : Call {
    component = ui::kit::kitExternalLink
    arguments = [links_n15_a_id, links_n15_a_address]
    slots = [links_n15_children]
}

links_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "link"
}

links_n15_a_address : Argument {
    parameter = "address"
    form = Binding
    value = links_n15_a_address_v
}

links_n15_a_address_v : Binding {
    expression = "tracker"
    dependencies = ["tracker"]
}

links_n15_children : SlotFill {
    slot = "children"
    content = [links_n15_text]
}

links_n15_text : Body {
    form = TextRuns
    runs = links_n15_runs
}

links_n15_runs : TextRuns {
    runs = [links_n15_r0]
}

links_n15_r0 : Run {
    form = Binding
    binding = links_n15_r0_v
}

links_n15_r0_v : Binding {
    expression = "i.title"
    dependencies = ["i.title"]
}
