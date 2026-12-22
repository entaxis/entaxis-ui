spec 0.1

package hub

use ui::{Appearance, Argument, Binding, Body, Call, Choose, Component, Element, Message, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The parts of a machine, one at a time; the part in the middle, the parts it needs before it and the parts that need it after it, each a link that puts that part in the middle, and a menu that chooses one.
dependents : Component {
    symbol = "Dependents"
    parameters = [dependents_p_parts, dependents_p_link]
    body = dependents_n0
}

dependents_p_parts : Parameter {
    name = "parts"
    valueType = "List<bench::Part>"
}

dependents_p_link : Parameter {
    name = "link"
    valueType = "Text"
    default = "#neighbours.body.map.parts.{id}.part"
}

dependents_n0 : Body {
    form = Call
    call = dependents_n0_call
}

dependents_n0_call : Call {
    component = ui::kit::kitSiteShell
    arguments = [dependents_n0_a_id]
    slots = [dependents_n0_children]
}

dependents_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "neighbours"
}

dependents_n0_children : SlotFill {
    slot = "children"
    content = [dependents_n1]
}

dependents_n1 : Body {
    form = Call
    call = dependents_n1_call
}

dependents_n1_call : Call {
    component = ui::kit::kitPageMain
    arguments = [dependents_n1_a_id]
    slots = [dependents_n1_children]
}

dependents_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
}

dependents_n1_children : SlotFill {
    slot = "children"
    content = [dependents_n2]
}

dependents_n2 : Body {
    form = Call
    call = dependents_n2_call
}

dependents_n2_call : Call {
    component = ui::kit::kitPanel
    arguments = [dependents_n2_a_id]
    slots = [dependents_n2_children]
}

dependents_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "map"
}

dependents_n2_children : SlotFill {
    slot = "children"
    content = [dependents_n3, dependents_n8]
}

dependents_n3 : Body {
    form = Call
    call = dependents_n3_call
}

dependents_n3_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [dependents_n3_a_id]
    slots = [dependents_n3_children]
}

dependents_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

dependents_n3_children : SlotFill {
    slot = "children"
    content = [dependents_n4, dependents_n5]
}

dependents_n4 : Body {
    form = Call
    call = dependents_n4_call
}

dependents_n4_call : Call {
    component = ui::kit::kitSubheading
    arguments = [dependents_n4_a_id]
    slots = [dependents_n4_children]
}

dependents_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

dependents_n4_children : SlotFill {
    slot = "children"
    content = [dependents_n4_text]
}

dependents_n4_text : Body {
    form = TextRuns
    runs = dependents_n4_runs
}

dependents_n4_runs : TextRuns {
    runs = [dependents_n4_r0]
}

dependents_n4_r0 : Run {
    form = Literal
    literal = "Parts"
}

dependents_n5 : Body {
    form = Call
    call = dependents_n5_call
}

dependents_n5_call : Call {
    component = ui::kit::kitMenu
    arguments = [dependents_n5_a_id, dependents_n5_a_label]
    slots = [dependents_n5_children]
}

dependents_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "choose"
}

dependents_n5_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Select a part"
}

dependents_n5_children : SlotFill {
    slot = "children"
    content = [dependents_n6]
}

dependents_n6 : Body {
    form = Repeat
    repeat = dependents_n6_repeat
}

dependents_n6_repeat : Repeat {
    collection = dependents_n6_of
    item = "p"
    key = dependents_n7_key
    body = dependents_n7
}

dependents_n6_of : Binding {
    expression = "parts"
    resultType = "List"
    dependencies = ["parts"]
}

dependents_n7_key : Binding {
    expression = "p.id"
    dependencies = ["p.id"]
}

dependents_n7 : Body {
    form = Call
    call = dependents_n7_call
}

dependents_n7_call : Call {
    component = ui::kit::kitTextLink
    arguments = [dependents_n7_a_id, dependents_n7_a_href]
    slots = [dependents_n7_children]
}

dependents_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "part"
}

dependents_n7_a_href : Argument {
    parameter = "href"
    form = Message
    message = dependents_n7_a_href_message
}

dependents_n7_a_href_message : Message {
    key = "link"
    arguments = [dependents_n7_a_href_message_id]
}

dependents_n7_a_href_message_id : Argument {
    parameter = "id"
    form = Binding
    value = dependents_n7_a_href_message_id_v
}

dependents_n7_a_href_message_id_v : Binding {
    expression = "p.id"
    dependencies = ["p.id"]
}

dependents_n7_children : SlotFill {
    slot = "children"
    content = [dependents_n7_text]
}

dependents_n7_text : Body {
    form = TextRuns
    runs = dependents_n7_runs
}

dependents_n7_runs : TextRuns {
    runs = [dependents_n7_r0]
}

dependents_n7_r0 : Run {
    form = Binding
    binding = dependents_n7_r0_v
}

dependents_n7_r0_v : Binding {
    expression = "p.name"
    dependencies = ["p.name"]
}

dependents_n8 : Body {
    form = Call
    call = dependents_n8_call
}

dependents_n8_call : Call {
    component = ui::kit::kitViews
    arguments = [dependents_n8_a_id]
    slots = [dependents_n8_children]
}

dependents_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parts"
}

dependents_n8_children : SlotFill {
    slot = "children"
    content = [dependents_n9]
}

dependents_n9 : Body {
    form = Repeat
    repeat = dependents_n9_repeat
}

dependents_n9_repeat : Repeat {
    collection = dependents_n9_of
    item = "p"
    key = dependents_n10_key
    body = dependents_n10
}

dependents_n9_of : Binding {
    expression = "parts"
    resultType = "List"
    dependencies = ["parts"]
}

dependents_n10_key : Binding {
    expression = "p.id"
    dependencies = ["p.id"]
}

dependents_n10 : Body {
    form = Call
    call = dependents_n10_call
}

dependents_n10_call : Call {
    component = ui::kit::kitView
    arguments = [dependents_n10_a_id]
    slots = [dependents_n10_children]
}

dependents_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "part"
}

dependents_n10_children : SlotFill {
    slot = "children"
    content = [dependents_n11]
}

dependents_n11 : Body {
    form = Call
    call = dependents_n11_call
}

dependents_n11_call : Call {
    component = ui::kit::kitHub
    arguments = [dependents_n11_a_id]
    slots = [dependents_n11_children]
}

dependents_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "hub"
}

dependents_n11_children : SlotFill {
    slot = "children"
    content = [dependents_n12, dependents_n19, dependents_n22]
}

dependents_n12 : Body {
    form = Call
    call = dependents_n12_call
}

dependents_n12_call : Call {
    component = ui::kit::kitHubBefore
    arguments = [dependents_n12_a_id]
    slots = [dependents_n12_children]
}

dependents_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "needs"
}

dependents_n12_children : SlotFill {
    slot = "children"
    content = [dependents_n13, dependents_n14]
}

dependents_n13 : Body {
    form = Call
    call = dependents_n13_call
}

dependents_n13_call : Call {
    component = ui::kit::kitLabel
    arguments = [dependents_n13_a_id]
    slots = [dependents_n13_children]
}

dependents_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

dependents_n13_children : SlotFill {
    slot = "children"
    content = [dependents_n13_text]
}

dependents_n13_text : Body {
    form = TextRuns
    runs = dependents_n13_runs
}

dependents_n13_runs : TextRuns {
    runs = [dependents_n13_r0]
}

dependents_n13_r0 : Run {
    form = Literal
    literal = "Needs"
}

dependents_n14 : Body {
    form = Call
    call = dependents_n14_call
}

dependents_n14_call : Call {
    component = ui::kit::kitHubNodes
    arguments = [dependents_n14_a_id, dependents_n14_a_label]
    slots = [dependents_n14_children]
}

dependents_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "nodes"
}

dependents_n14_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Needs"
}

dependents_n14_children : SlotFill {
    slot = "children"
    content = [dependents_n15]
}

dependents_n15 : Body {
    form = Repeat
    repeat = dependents_n15_repeat
}

dependents_n15_repeat : Repeat {
    collection = dependents_n15_of
    item = "n"
    key = dependents_n16_key
    body = dependents_n16
}

dependents_n15_of : Binding {
    expression = "p.needs"
    resultType = "List"
    dependencies = ["p.needs"]
}

dependents_n16_key : Binding {
    expression = "n.id"
    dependencies = ["n.id"]
}

dependents_n16 : Body {
    form = Call
    call = dependents_n16_call
}

dependents_n16_call : Call {
    component = ui::kit::kitHubNode
    arguments = [dependents_n16_a_id]
    slots = [dependents_n16_children]
}

dependents_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "need"
}

dependents_n16_children : SlotFill {
    slot = "children"
    content = [dependents_n17, dependents_n18]
}

dependents_n17 : Body {
    form = Element
    element = dependents_n17_el
}

dependents_n17_el : Element {
    id = "icon"
    kind = Image
    source = bench::cog
    appearance = dependents_n17_app
    semantics = dependents_n17_sem
}

dependents_n17_app : Appearance {
    variant = dependents_n17_variant
}

dependents_n17_variant : TextRuns {
    runs = [dependents_n17_variant_r0]
}

dependents_n17_variant_r0 : Run {
    form = Literal
    literal = "kit-icon"
}

dependents_n17_sem : Semantics {
    decorative = true
}

dependents_n18 : Body {
    form = Call
    call = dependents_n18_call
}

dependents_n18_call : Call {
    component = ui::kit::kitTextLink
    arguments = [dependents_n18_a_id, dependents_n18_a_href]
    slots = [dependents_n18_children]
}

dependents_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

dependents_n18_a_href : Argument {
    parameter = "href"
    form = Message
    message = dependents_n18_a_href_message
}

dependents_n18_a_href_message : Message {
    key = "link"
    arguments = [dependents_n18_a_href_message_id]
}

dependents_n18_a_href_message_id : Argument {
    parameter = "id"
    form = Binding
    value = dependents_n18_a_href_message_id_v
}

dependents_n18_a_href_message_id_v : Binding {
    expression = "n.id"
    dependencies = ["n.id"]
}

dependents_n18_children : SlotFill {
    slot = "children"
    content = [dependents_n18_text]
}

dependents_n18_text : Body {
    form = TextRuns
    runs = dependents_n18_runs
}

dependents_n18_runs : TextRuns {
    runs = [dependents_n18_r0]
}

dependents_n18_r0 : Run {
    form = Binding
    binding = dependents_n18_r0_v
}

dependents_n18_r0_v : Binding {
    expression = "n.name"
    dependencies = ["n.name"]
}

dependents_n19 : Body {
    form = Call
    call = dependents_n19_call
}

dependents_n19_call : Call {
    component = ui::kit::kitHubCenter
    arguments = [dependents_n19_a_id]
    slots = [dependents_n19_children]
}

dependents_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "center"
}

dependents_n19_children : SlotFill {
    slot = "children"
    content = [dependents_n20, dependents_n21]
}

dependents_n20 : Body {
    form = Element
    element = dependents_n20_el
}

dependents_n20_el : Element {
    id = "icon"
    kind = Image
    source = bench::cog
    appearance = dependents_n20_app
    semantics = dependents_n20_sem
}

dependents_n20_app : Appearance {
    variant = dependents_n20_variant
}

dependents_n20_variant : TextRuns {
    runs = [dependents_n20_variant_r0]
}

dependents_n20_variant_r0 : Run {
    form = Literal
    literal = "kit-icon"
}

dependents_n20_sem : Semantics {
    decorative = true
}

dependents_n21 : Body {
    form = Call
    call = dependents_n21_call
}

dependents_n21_call : Call {
    component = ui::kit::kitParagraph
    arguments = [dependents_n21_a_id]
    slots = [dependents_n21_children]
}

dependents_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

dependents_n21_children : SlotFill {
    slot = "children"
    content = [dependents_n21_text]
}

dependents_n21_text : Body {
    form = TextRuns
    runs = dependents_n21_runs
}

dependents_n21_runs : TextRuns {
    runs = [dependents_n21_r0]
}

dependents_n21_r0 : Run {
    form = Binding
    binding = dependents_n21_r0_v
}

dependents_n21_r0_v : Binding {
    expression = "p.name"
    dependencies = ["p.name"]
}

dependents_n22 : Body {
    form = Call
    call = dependents_n22_call
}

dependents_n22_call : Call {
    component = ui::kit::kitHubAfter
    arguments = [dependents_n22_a_id]
    slots = [dependents_n22_children]
}

dependents_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "users"
}

dependents_n22_children : SlotFill {
    slot = "children"
    content = [dependents_n23, dependents_n24]
}

dependents_n23 : Body {
    form = Call
    call = dependents_n23_call
}

dependents_n23_call : Call {
    component = ui::kit::kitLabel
    arguments = [dependents_n23_a_id]
    slots = [dependents_n23_children]
}

dependents_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

dependents_n23_children : SlotFill {
    slot = "children"
    content = [dependents_n23_text]
}

dependents_n23_text : Body {
    form = TextRuns
    runs = dependents_n23_runs
}

dependents_n23_runs : TextRuns {
    runs = [dependents_n23_r0]
}

dependents_n23_r0 : Run {
    form = Literal
    literal = "Needed by"
}

dependents_n24 : Body {
    form = Call
    call = dependents_n24_call
}

dependents_n24_call : Call {
    component = ui::kit::kitHubNodes
    arguments = [dependents_n24_a_id, dependents_n24_a_label]
    slots = [dependents_n24_children]
}

dependents_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "nodes"
}

dependents_n24_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Needed by"
}

dependents_n24_children : SlotFill {
    slot = "children"
    content = [dependents_n25]
}

dependents_n25 : Body {
    form = Repeat
    repeat = dependents_n25_repeat
}

dependents_n25_repeat : Repeat {
    collection = dependents_n25_of
    item = "u"
    key = dependents_n26_key
    body = dependents_n26
}

dependents_n25_of : Binding {
    expression = "parts"
    resultType = "List"
    dependencies = ["parts"]
}

dependents_n26_key : Binding {
    expression = "u.id"
    dependencies = ["u.id"]
}

dependents_n26 : Body {
    form = Choose
    choose = dependents_n26_choose
}

dependents_n26_choose : Choose {
    predicate = dependents_n26_test
    thenBody = dependents_n27
}

dependents_n26_test : Binding {
    expression = "count(u.needs, p) > 0"
    resultType = "Bool"
    dependencies = ["u.needs", "p"]
}

dependents_n27 : Body {
    form = Call
    call = dependents_n27_call
}

dependents_n27_call : Call {
    component = ui::kit::kitHubNode
    arguments = [dependents_n27_a_id]
    slots = [dependents_n27_children]
}

dependents_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "user"
}

dependents_n27_children : SlotFill {
    slot = "children"
    content = [dependents_n28, dependents_n29]
}

dependents_n28 : Body {
    form = Element
    element = dependents_n28_el
}

dependents_n28_el : Element {
    id = "icon"
    kind = Image
    source = bench::cog
    appearance = dependents_n28_app
    semantics = dependents_n28_sem
}

dependents_n28_app : Appearance {
    variant = dependents_n28_variant
}

dependents_n28_variant : TextRuns {
    runs = [dependents_n28_variant_r0]
}

dependents_n28_variant_r0 : Run {
    form = Literal
    literal = "kit-icon"
}

dependents_n28_sem : Semantics {
    decorative = true
}

dependents_n29 : Body {
    form = Call
    call = dependents_n29_call
}

dependents_n29_call : Call {
    component = ui::kit::kitTextLink
    arguments = [dependents_n29_a_id, dependents_n29_a_href]
    slots = [dependents_n29_children]
}

dependents_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

dependents_n29_a_href : Argument {
    parameter = "href"
    form = Message
    message = dependents_n29_a_href_message
}

dependents_n29_a_href_message : Message {
    key = "link"
    arguments = [dependents_n29_a_href_message_id]
}

dependents_n29_a_href_message_id : Argument {
    parameter = "id"
    form = Binding
    value = dependents_n29_a_href_message_id_v
}

dependents_n29_a_href_message_id_v : Binding {
    expression = "u.id"
    dependencies = ["u.id"]
}

dependents_n29_children : SlotFill {
    slot = "children"
    content = [dependents_n29_text]
}

dependents_n29_text : Body {
    form = TextRuns
    runs = dependents_n29_runs
}

dependents_n29_runs : TextRuns {
    runs = [dependents_n29_r0]
}

dependents_n29_r0 : Run {
    form = Binding
    binding = dependents_n29_r0_v
}

dependents_n29_r0_v : Binding {
    expression = "u.name"
    dependencies = ["u.name"]
}
