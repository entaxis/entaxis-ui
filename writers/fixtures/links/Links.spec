spec 0.1

package links

use ui::{Argument, Binding, Body, Call, Component, Element, Parameter, Repeat, Run, SlotFill, TextRuns}

# Links of an authored screen; to an anchor of the page, to another page of the site, to a file the build ships beside the pages and, in a table of the model's records, from each record's row to an external address that the page's argument gives whole; and the cards of four chapters, each with one link.
links : Component {
    symbol = "Links"
    parameters = [links_p_issues, links_p_tracker, links_p_chapter]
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

links_p_chapter : Parameter {
    name = "chapter"
    valueType = "Text"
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
    content = [links_n1, links_n2, links_n6, links_n16]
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
    key = links_key_m
    body = links_n12
}

links_n11_of : Binding {
    expression = "issues"
    resultType = "List"
    dependencies = ["issues"]
}

links_key_m : Binding {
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

links_n16 : Body {
    form = Call
    call = links_n16_call
}

links_n16_call : Call {
    component = ui::kit::kitCardGrid
    arguments = [links_n16_a_id, links_n16_a_label]
    slots = [links_n16_children]
}

links_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "chapters"
}

links_n16_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Chapters"
}

links_n16_children : SlotFill {
    slot = "children"
    content = [links_n17, links_n22, links_n27, links_n32]
}

links_n17 : Body {
    form = Call
    call = links_n17_call
}

links_n17_call : Call {
    component = ui::kit::kitCard
    arguments = [links_n17_a_id]
    slots = [links_n17_children]
}

links_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "first"
}

links_n17_children : SlotFill {
    slot = "children"
    content = [links_n18, links_n19, links_n20, links_n21]
}

links_n18 : Body {
    form = Call
    call = links_n18_call
}

links_n18_call : Call {
    component = ui::kit::kitLabel
    arguments = [links_n18_a_id]
    slots = [links_n18_children]
}

links_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "number"
}

links_n18_children : SlotFill {
    slot = "children"
    content = [links_n18_text]
}

links_n18_text : Body {
    form = TextRuns
    runs = links_n18_runs
}

links_n18_runs : TextRuns {
    runs = [links_n18_r0]
}

links_n18_r0 : Run {
    form = Literal
    literal = "01"
}

links_n19 : Body {
    form = Call
    call = links_n19_call
}

links_n19_call : Call {
    component = ui::kit::kitTextLink
    arguments = [links_n19_a_id, links_n19_a_href]
    slots = [links_n19_children]
}

links_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "open"
}

links_n19_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "guide/about.html"
}

links_n19_children : SlotFill {
    slot = "children"
    content = [links_n19_text]
}

links_n19_text : Body {
    form = TextRuns
    runs = links_n19_runs
}

links_n19_runs : TextRuns {
    runs = [links_n19_r0]
}

links_n19_r0 : Run {
    form = Literal
    literal = "What a link names"
}

links_n20 : Body {
    form = Call
    call = links_n20_call
}

links_n20_call : Call {
    component = ui::kit::kitParagraph
    arguments = [links_n20_a_id]
    slots = [links_n20_children]
}

links_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lead"
}

links_n20_children : SlotFill {
    slot = "children"
    content = [links_n20_text]
}

links_n20_text : Body {
    form = TextRuns
    runs = links_n20_runs
}

links_n20_runs : TextRuns {
    runs = [links_n20_r0]
}

links_n20_r0 : Run {
    form = Literal
    literal = "The text of a link says what it opens, so that a reader can decide before the page changes."
}

links_n21 : Body {
    form = Call
    call = links_n21_call
}

links_n21_call : Call {
    component = ui::kit::kitLabel
    arguments = [links_n21_a_id]
    slots = [links_n21_children]
}

links_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "minutes"
}

links_n21_children : SlotFill {
    slot = "children"
    content = [links_n21_text]
}

links_n21_text : Body {
    form = TextRuns
    runs = links_n21_runs
}

links_n21_runs : TextRuns {
    runs = [links_n21_r0]
}

links_n21_r0 : Run {
    form = Literal
    literal = "4 min read"
}

links_n22 : Body {
    form = Call
    call = links_n22_call
}

links_n22_call : Call {
    component = ui::kit::kitCard
    arguments = [links_n22_a_id]
    slots = [links_n22_children]
}

links_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "second"
}

links_n22_children : SlotFill {
    slot = "children"
    content = [links_n23, links_n24, links_n25, links_n26]
}

links_n23 : Body {
    form = Call
    call = links_n23_call
}

links_n23_call : Call {
    component = ui::kit::kitLabel
    arguments = [links_n23_a_id]
    slots = [links_n23_children]
}

links_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "number"
}

links_n23_children : SlotFill {
    slot = "children"
    content = [links_n23_text]
}

links_n23_text : Body {
    form = TextRuns
    runs = links_n23_runs
}

links_n23_runs : TextRuns {
    runs = [links_n23_r0]
}

links_n23_r0 : Run {
    form = Literal
    literal = "02"
}

links_n24 : Body {
    form = Call
    call = links_n24_call
}

links_n24_call : Call {
    component = ui::kit::kitTextLink
    arguments = [links_n24_a_id, links_n24_a_href]
    slots = [links_n24_children]
}

links_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "open"
}

links_n24_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "#links.issues"
}

links_n24_children : SlotFill {
    slot = "children"
    content = [links_n24_text]
}

links_n24_text : Body {
    form = TextRuns
    runs = links_n24_runs
}

links_n24_runs : TextRuns {
    runs = [links_n24_r0]
}

links_n24_r0 : Run {
    form = Literal
    literal = "AnUnbrokenChapterNameWithNoSpacesOrHyphensToAllowAnyOrdinaryLineBreaksAtAll"
}

links_n25 : Body {
    form = Call
    call = links_n25_call
}

links_n25_call : Call {
    component = ui::kit::kitParagraph
    arguments = [links_n25_a_id]
    slots = [links_n25_children]
}

links_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lead"
}

links_n25_children : SlotFill {
    slot = "children"
    content = [links_n25_text]
}

links_n25_text : Body {
    form = TextRuns
    runs = links_n25_runs
}

links_n25_runs : TextRuns {
    runs = [links_n25_r0]
}

links_n25_r0 : Run {
    form = Literal
    literal = "A name without a place to break it."
}

links_n26 : Body {
    form = Call
    call = links_n26_call
}

links_n26_call : Call {
    component = ui::kit::kitLabel
    arguments = [links_n26_a_id]
    slots = [links_n26_children]
}

links_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "minutes"
}

links_n26_children : SlotFill {
    slot = "children"
    content = [links_n26_text]
}

links_n26_text : Body {
    form = TextRuns
    runs = links_n26_runs
}

links_n26_runs : TextRuns {
    runs = [links_n26_r0]
}

links_n26_r0 : Run {
    form = Literal
    literal = "1 min read"
}

links_n27 : Body {
    form = Call
    call = links_n27_call
}

links_n27_call : Call {
    component = ui::kit::kitCard
    arguments = [links_n27_a_id]
    slots = [links_n27_children]
}

links_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "third"
}

links_n27_children : SlotFill {
    slot = "children"
    content = [links_n28, links_n29, links_n30, links_n31]
}

links_n28 : Body {
    form = Call
    call = links_n28_call
}

links_n28_call : Call {
    component = ui::kit::kitLabel
    arguments = [links_n28_a_id]
    slots = [links_n28_children]
}

links_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "number"
}

links_n28_children : SlotFill {
    slot = "children"
    content = [links_n28_text]
}

links_n28_text : Body {
    form = TextRuns
    runs = links_n28_runs
}

links_n28_runs : TextRuns {
    runs = [links_n28_r0]
}

links_n28_r0 : Run {
    form = Literal
    literal = "03"
}

links_n29 : Body {
    form = Call
    call = links_n29_call
}

links_n29_call : Call {
    component = ui::kit::kitTextLink
    arguments = [links_n29_a_id, links_n29_a_href]
    slots = [links_n29_children]
}

links_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "open"
}

links_n29_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "#links.issues"
}

links_n29_children : SlotFill {
    slot = "children"
    content = [links_n29_text]
}

links_n29_text : Body {
    form = TextRuns
    runs = links_n29_runs
}

links_n29_runs : TextRuns {
    runs = [links_n29_r0]
}

links_n29_r0 : Run {
    form = Literal
    literal = "فهم مساحة الحالات وكيفية استكشاف كل انتقال ممكن والتحقق من نتائج العمليات المختلفة"
}

links_n30 : Body {
    form = Call
    call = links_n30_call
}

links_n30_call : Call {
    component = ui::kit::kitParagraph
    arguments = [links_n30_a_id]
    slots = [links_n30_children]
}

links_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lead"
}

links_n30_children : SlotFill {
    slot = "children"
    content = [links_n30_text]
}

links_n30_text : Body {
    form = TextRuns
    runs = links_n30_runs
}

links_n30_runs : TextRuns {
    runs = [links_n30_r0]
}

links_n30_r0 : Run {
    form = Literal
    literal = "A name in a script that runs from right to left."
}

links_n31 : Body {
    form = Call
    call = links_n31_call
}

links_n31_call : Call {
    component = ui::kit::kitLabel
    arguments = [links_n31_a_id]
    slots = [links_n31_children]
}

links_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "minutes"
}

links_n31_children : SlotFill {
    slot = "children"
    content = [links_n31_text]
}

links_n31_text : Body {
    form = TextRuns
    runs = links_n31_runs
}

links_n31_runs : TextRuns {
    runs = [links_n31_r0]
}

links_n31_r0 : Run {
    form = Literal
    literal = "2 min read"
}

links_n32 : Body {
    form = Call
    call = links_n32_call
}

links_n32_call : Call {
    component = ui::kit::kitCard
    arguments = [links_n32_a_id]
    slots = [links_n32_children]
}

links_n32_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fourth"
}

links_n32_children : SlotFill {
    slot = "children"
    content = [links_n33, links_n34, links_n35, links_n36]
}

links_n33 : Body {
    form = Call
    call = links_n33_call
}

links_n33_call : Call {
    component = ui::kit::kitLabel
    arguments = [links_n33_a_id]
    slots = [links_n33_children]
}

links_n33_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "number"
}

links_n33_children : SlotFill {
    slot = "children"
    content = [links_n33_text]
}

links_n33_text : Body {
    form = TextRuns
    runs = links_n33_runs
}

links_n33_runs : TextRuns {
    runs = [links_n33_r0]
}

links_n33_r0 : Run {
    form = Literal
    literal = "04"
}

links_n34 : Body {
    form = Call
    call = links_n34_call
}

links_n34_call : Call {
    component = ui::kit::kitTextLink
    arguments = [links_n34_a_id, links_n34_a_href]
    slots = [links_n34_children]
}

links_n34_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "open"
}

links_n34_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "#links.issues"
}

links_n34_children : SlotFill {
    slot = "children"
    content = [links_n34_text]
}

links_n34_text : Body {
    form = TextRuns
    runs = links_n34_runs
}

links_n34_runs : TextRuns {
    runs = [links_n34_r0]
}

links_n34_r0 : Run {
    form = Binding
    binding = links_n34_r0_v
}

links_n34_r0_v : Binding {
    expression = "chapter"
    dependencies = ["chapter"]
}

links_n35 : Body {
    form = Call
    call = links_n35_call
}

links_n35_call : Call {
    component = ui::kit::kitParagraph
    arguments = [links_n35_a_id]
    slots = [links_n35_children]
}

links_n35_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lead"
}

links_n35_children : SlotFill {
    slot = "children"
    content = [links_n35_text]
}

links_n35_text : Body {
    form = TextRuns
    runs = links_n35_runs
}

links_n35_runs : TextRuns {
    runs = [links_n35_r0]
}

links_n35_r0 : Run {
    form = Literal
    literal = "A name that holds markup."
}

links_n36 : Body {
    form = Call
    call = links_n36_call
}

links_n36_call : Call {
    component = ui::kit::kitLabel
    arguments = [links_n36_a_id]
    slots = [links_n36_children]
}

links_n36_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "minutes"
}

links_n36_children : SlotFill {
    slot = "children"
    content = [links_n36_text]
}

links_n36_text : Body {
    form = TextRuns
    runs = links_n36_runs
}

links_n36_runs : TextRuns {
    runs = [links_n36_r0]
}

links_n36_r0 : Run {
    form = Literal
    literal = "1 min read"
}
