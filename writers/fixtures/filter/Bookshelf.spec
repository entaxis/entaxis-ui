spec 0.1

package filter

use ui::{Argument, Binding, Body, Call, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The books of a synthetic library as rows that open, chosen by floor and by subject, with how many show.
bookshelf : Component {
    symbol = "Bookshelf"
    parameters = [bookshelf_p_books]
    body = bookshelf_n0
}

bookshelf_p_books : Parameter {
    name = "books"
    valueType = "List<library::Book>"
}

bookshelf_n0 : Body {
    form = Call
    call = bookshelf_n0_call
}

bookshelf_n0_call : Call {
    component = ui::kit::kitSiteShell
    arguments = [bookshelf_n0_a_id]
    slots = [bookshelf_n0_children]
}

bookshelf_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "site"
}

bookshelf_n0_children : SlotFill {
    slot = "children"
    content = [bookshelf_n1]
}

bookshelf_n1 : Body {
    form = Call
    call = bookshelf_n1_call
}

bookshelf_n1_call : Call {
    component = ui::kit::kitPageMain
    arguments = [bookshelf_n1_a_id]
    slots = [bookshelf_n1_children]
}

bookshelf_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
}

bookshelf_n1_children : SlotFill {
    slot = "children"
    content = [bookshelf_n2, bookshelf_n3]
}

bookshelf_n2 : Body {
    form = Call
    call = bookshelf_n2_call
}

bookshelf_n2_call : Call {
    component = ui::kit::kitHeading
    arguments = [bookshelf_n2_a_id]
    slots = [bookshelf_n2_children]
}

bookshelf_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

bookshelf_n2_children : SlotFill {
    slot = "children"
    content = [bookshelf_n2_text]
}

bookshelf_n2_text : Body {
    form = TextRuns
    runs = bookshelf_n2_runs
}

bookshelf_n2_runs : TextRuns {
    runs = [bookshelf_n2_r0]
}

bookshelf_n2_r0 : Run {
    form = Literal
    literal = "Catalogue"
}

bookshelf_n3 : Body {
    form = Call
    call = bookshelf_n3_call
}

bookshelf_n3_call : Call {
    component = ui::kit::kitPanel
    arguments = [bookshelf_n3_a_id]
    slots = [bookshelf_n3_children]
}

bookshelf_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "books"
}

bookshelf_n3_children : SlotFill {
    slot = "children"
    content = [bookshelf_n4]
}

bookshelf_n4 : Body {
    form = Call
    call = bookshelf_n4_call
}

bookshelf_n4_call : Call {
    component = ui::kit::kitFiltered
    arguments = [bookshelf_n4_a_id]
    slots = [bookshelf_n4_children]
}

bookshelf_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "list"
}

bookshelf_n4_children : SlotFill {
    slot = "children"
    content = [bookshelf_n5, bookshelf_n9, bookshelf_n14, bookshelf_n15]
}

bookshelf_n5 : Body {
    form = Call
    call = bookshelf_n5_call
}

bookshelf_n5_call : Call {
    component = ui::kit::kitFilter
    arguments = [bookshelf_n5_a_id, bookshelf_n5_a_label, bookshelf_n5_a_facet]
    slots = [bookshelf_n5_children]
}

bookshelf_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "floor"
}

bookshelf_n5_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Floor"
}

bookshelf_n5_a_facet : Argument {
    parameter = "facet"
    form = Literal
    literal = "floor"
}

bookshelf_n5_children : SlotFill {
    slot = "children"
    content = [bookshelf_n6, bookshelf_n7, bookshelf_n8]
}

bookshelf_n6 : Body {
    form = Call
    call = bookshelf_n6_call
}

bookshelf_n6_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [bookshelf_n6_a_id]
    slots = [bookshelf_n6_children]
}

bookshelf_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "all"
}

bookshelf_n6_children : SlotFill {
    slot = "children"
    content = [bookshelf_n6_text]
}

bookshelf_n6_text : Body {
    form = TextRuns
    runs = bookshelf_n6_runs
}

bookshelf_n6_runs : TextRuns {
    runs = [bookshelf_n6_r0, bookshelf_n6_r1]
}

bookshelf_n6_r0 : Run {
    form = Literal
    literal = "All · "
}

bookshelf_n6_r1 : Run {
    form = Binding
    binding = bookshelf_n6_r1_v
}

bookshelf_n6_r1_v : Binding {
    expression = "count(books)"
    dependencies = ["books"]
}

bookshelf_n7 : Body {
    form = Call
    call = bookshelf_n7_call
}

bookshelf_n7_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [bookshelf_n7_a_id, bookshelf_n7_a_value]
    slots = [bookshelf_n7_children]
}

bookshelf_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lower"
}

bookshelf_n7_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Lower"
}

bookshelf_n7_children : SlotFill {
    slot = "children"
    content = [bookshelf_n7_text]
}

bookshelf_n7_text : Body {
    form = TextRuns
    runs = bookshelf_n7_runs
}

bookshelf_n7_runs : TextRuns {
    runs = [bookshelf_n7_r0, bookshelf_n7_r1]
}

bookshelf_n7_r0 : Run {
    form = Literal
    literal = "Lower · "
}

bookshelf_n7_r1 : Run {
    form = Binding
    binding = bookshelf_n7_r1_v
}

bookshelf_n7_r1_v : Binding {
    expression = "count(books.floor, Lower)"
    dependencies = ["books.floor"]
}

bookshelf_n8 : Body {
    form = Call
    call = bookshelf_n8_call
}

bookshelf_n8_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [bookshelf_n8_a_id, bookshelf_n8_a_value]
    slots = [bookshelf_n8_children]
}

bookshelf_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "upper"
}

bookshelf_n8_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Upper"
}

bookshelf_n8_children : SlotFill {
    slot = "children"
    content = [bookshelf_n8_text]
}

bookshelf_n8_text : Body {
    form = TextRuns
    runs = bookshelf_n8_runs
}

bookshelf_n8_runs : TextRuns {
    runs = [bookshelf_n8_r0, bookshelf_n8_r1]
}

bookshelf_n8_r0 : Run {
    form = Literal
    literal = "Upper · "
}

bookshelf_n8_r1 : Run {
    form = Binding
    binding = bookshelf_n8_r1_v
}

bookshelf_n8_r1_v : Binding {
    expression = "count(books.floor, Upper)"
    dependencies = ["books.floor"]
}

bookshelf_n9 : Body {
    form = Call
    call = bookshelf_n9_call
}

bookshelf_n9_call : Call {
    component = ui::kit::kitFilter
    arguments = [bookshelf_n9_a_id, bookshelf_n9_a_label, bookshelf_n9_a_facet]
    slots = [bookshelf_n9_children]
}

bookshelf_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "subject"
}

bookshelf_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Subject"
}

bookshelf_n9_a_facet : Argument {
    parameter = "facet"
    form = Literal
    literal = "subject"
}

bookshelf_n9_children : SlotFill {
    slot = "children"
    content = [bookshelf_n10, bookshelf_n11, bookshelf_n12, bookshelf_n13]
}

bookshelf_n10 : Body {
    form = Call
    call = bookshelf_n10_call
}

bookshelf_n10_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [bookshelf_n10_a_id]
    slots = [bookshelf_n10_children]
}

bookshelf_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "all"
}

bookshelf_n10_children : SlotFill {
    slot = "children"
    content = [bookshelf_n10_text]
}

bookshelf_n10_text : Body {
    form = TextRuns
    runs = bookshelf_n10_runs
}

bookshelf_n10_runs : TextRuns {
    runs = [bookshelf_n10_r0]
}

bookshelf_n10_r0 : Run {
    form = Literal
    literal = "All"
}

bookshelf_n11 : Body {
    form = Call
    call = bookshelf_n11_call
}

bookshelf_n11_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [bookshelf_n11_a_id, bookshelf_n11_a_value]
    slots = [bookshelf_n11_children]
}

bookshelf_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "maps"
}

bookshelf_n11_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Maps"
}

bookshelf_n11_children : SlotFill {
    slot = "children"
    content = [bookshelf_n11_text]
}

bookshelf_n11_text : Body {
    form = TextRuns
    runs = bookshelf_n11_runs
}

bookshelf_n11_runs : TextRuns {
    runs = [bookshelf_n11_r0]
}

bookshelf_n11_r0 : Run {
    form = Literal
    literal = "Maps"
}

bookshelf_n12 : Body {
    form = Call
    call = bookshelf_n12_call
}

bookshelf_n12_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [bookshelf_n12_a_id, bookshelf_n12_a_value]
    slots = [bookshelf_n12_children]
}

bookshelf_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "music"
}

bookshelf_n12_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Music"
}

bookshelf_n12_children : SlotFill {
    slot = "children"
    content = [bookshelf_n12_text]
}

bookshelf_n12_text : Body {
    form = TextRuns
    runs = bookshelf_n12_runs
}

bookshelf_n12_runs : TextRuns {
    runs = [bookshelf_n12_r0]
}

bookshelf_n12_r0 : Run {
    form = Literal
    literal = "Music"
}

bookshelf_n13 : Body {
    form = Call
    call = bookshelf_n13_call
}

bookshelf_n13_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [bookshelf_n13_a_id, bookshelf_n13_a_value]
    slots = [bookshelf_n13_children]
}

bookshelf_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rivers"
}

bookshelf_n13_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Rivers"
}

bookshelf_n13_children : SlotFill {
    slot = "children"
    content = [bookshelf_n13_text]
}

bookshelf_n13_text : Body {
    form = TextRuns
    runs = bookshelf_n13_runs
}

bookshelf_n13_runs : TextRuns {
    runs = [bookshelf_n13_r0]
}

bookshelf_n13_r0 : Run {
    form = Literal
    literal = "Rivers"
}

bookshelf_n14 : Body {
    form = Call
    call = bookshelf_n14_call
}

bookshelf_n14_call : Call {
    component = ui::kit::kitFilterCount
    arguments = [bookshelf_n14_a_id, bookshelf_n14_a_shownMessage]
    slots = [bookshelf_n14_children]
}

bookshelf_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "shown"
}

bookshelf_n14_a_shownMessage : Argument {
    parameter = "shownMessage"
    form = Literal
    literal = "{shown} of {total} books"
}

bookshelf_n14_children : SlotFill {
    slot = "children"
    content = [bookshelf_n14_text]
}

bookshelf_n14_text : Body {
    form = TextRuns
    runs = bookshelf_n14_runs
}

bookshelf_n14_runs : TextRuns {
    runs = [bookshelf_n14_r0, bookshelf_n14_r1]
}

bookshelf_n14_r0 : Run {
    form = Binding
    binding = bookshelf_n14_r0_v
}

bookshelf_n14_r0_v : Binding {
    expression = "count(books)"
    dependencies = ["books"]
}

bookshelf_n14_r1 : Run {
    form = Literal
    literal = " books"
}

bookshelf_n15 : Body {
    form = Call
    call = bookshelf_n15_call
}

bookshelf_n15_call : Call {
    component = ui::kit::kitRowList
    arguments = [bookshelf_n15_a_id, bookshelf_n15_a_label]
    slots = [bookshelf_n15_children]
}

bookshelf_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rows"
}

bookshelf_n15_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Books"
}

bookshelf_n15_children : SlotFill {
    slot = "children"
    content = [bookshelf_n16]
}

bookshelf_n16 : Body {
    form = Repeat
    repeat = bookshelf_n16_repeat
}

bookshelf_n16_repeat : Repeat {
    collection = bookshelf_n16_of
    item = "b"
    key = bookshelf_key_r
    body = bookshelf_n17
}

bookshelf_n16_of : Binding {
    expression = "books"
    resultType = "List"
    dependencies = ["books"]
}

bookshelf_key_r : Binding {
    expression = "b.id"
    dependencies = ["b.id"]
}

bookshelf_n17 : Body {
    form = Call
    call = bookshelf_n17_call
}

bookshelf_n17_call : Call {
    component = ui::kit::kitOpenRow
    arguments = [bookshelf_n17_a_id]
    slots = [bookshelf_n17_children]
}

bookshelf_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "book"
}

bookshelf_n17_children : SlotFill {
    slot = "children"
    content = [bookshelf_n18, bookshelf_n22, bookshelf_n23]
}

bookshelf_n18 : Body {
    form = Call
    call = bookshelf_n18_call
}

bookshelf_n18_call : Call {
    component = ui::kit::kitRowHead
    arguments = [bookshelf_n18_a_id]
    slots = [bookshelf_n18_children]
}

bookshelf_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

bookshelf_n18_children : SlotFill {
    slot = "children"
    content = [bookshelf_n19, bookshelf_n20, bookshelf_n21]
}

bookshelf_n19 : Body {
    form = Call
    call = bookshelf_n19_call
}

bookshelf_n19_call : Call {
    component = ui::kit::kitParagraph
    arguments = [bookshelf_n19_a_id]
    slots = [bookshelf_n19_children]
}

bookshelf_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

bookshelf_n19_children : SlotFill {
    slot = "children"
    content = [bookshelf_n19_text]
}

bookshelf_n19_text : Body {
    form = TextRuns
    runs = bookshelf_n19_runs
}

bookshelf_n19_runs : TextRuns {
    runs = [bookshelf_n19_r0]
}

bookshelf_n19_r0 : Run {
    form = Binding
    binding = bookshelf_n19_r0_v
}

bookshelf_n19_r0_v : Binding {
    expression = "b.title"
    dependencies = ["b.title"]
}

bookshelf_n20 : Body {
    form = Call
    call = bookshelf_n20_call
}

bookshelf_n20_call : Call {
    component = ui::kit::kitParagraph
    arguments = [bookshelf_n20_a_id]
    slots = [bookshelf_n20_children]
}

bookshelf_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

bookshelf_n20_children : SlotFill {
    slot = "children"
    content = [bookshelf_n20_text]
}

bookshelf_n20_text : Body {
    form = TextRuns
    runs = bookshelf_n20_runs
}

bookshelf_n20_runs : TextRuns {
    runs = [bookshelf_n20_r0, bookshelf_n20_r1]
}

bookshelf_n20_r0 : Run {
    form = Literal
    literal = "Kept as "
}

bookshelf_n20_r1 : Run {
    form = Binding
    binding = bookshelf_n20_r1_v
}

bookshelf_n20_r1_v : Binding {
    expression = "b.id"
    dependencies = ["b.id"]
}

bookshelf_n21 : Body {
    form = Call
    call = bookshelf_n21_call
}

bookshelf_n21_call : Call {
    component = ui::kit::kitBadge
    arguments = [bookshelf_n21_a_id, bookshelf_n21_a_facet]
    slots = [bookshelf_n21_children]
}

bookshelf_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "floor"
}

bookshelf_n21_a_facet : Argument {
    parameter = "facet"
    form = Literal
    literal = "floor"
}

bookshelf_n21_children : SlotFill {
    slot = "children"
    content = [bookshelf_n21_text]
}

bookshelf_n21_text : Body {
    form = TextRuns
    runs = bookshelf_n21_runs
}

bookshelf_n21_runs : TextRuns {
    runs = [bookshelf_n21_r0]
}

bookshelf_n21_r0 : Run {
    form = Binding
    binding = bookshelf_n21_r0_v
}

bookshelf_n21_r0_v : Binding {
    expression = "b.floor"
    dependencies = ["b.floor"]
}

bookshelf_n22 : Body {
    form = Call
    call = bookshelf_n22_call
}

bookshelf_n22_call : Call {
    component = ui::kit::kitCopyButton
    arguments = [bookshelf_n22_a_id, bookshelf_n22_a_value]
    slots = [bookshelf_n22_children]
}

bookshelf_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "copy"
}

bookshelf_n22_a_value : Argument {
    parameter = "value"
    form = Binding
    value = bookshelf_n22_a_value_v
}

bookshelf_n22_a_value_v : Binding {
    expression = "b.id"
    dependencies = ["b.id"]
}

bookshelf_n22_children : SlotFill {
    slot = "children"
    content = [bookshelf_n22_text]
}

bookshelf_n22_text : Body {
    form = TextRuns
    runs = bookshelf_n22_runs
}

bookshelf_n22_runs : TextRuns {
    runs = [bookshelf_n22_r0]
}

bookshelf_n22_r0 : Run {
    form = Literal
    literal = "Copy the name"
}

bookshelf_n23 : Body {
    form = Call
    call = bookshelf_n23_call
}

bookshelf_n23_call : Call {
    component = ui::kit::kitChipRow
    arguments = [bookshelf_n23_a_id, bookshelf_n23_a_label]
    slots = [bookshelf_n23_children]
}

bookshelf_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "subjects"
}

bookshelf_n23_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Subjects"
}

bookshelf_n23_children : SlotFill {
    slot = "children"
    content = [bookshelf_n24]
}

bookshelf_n24 : Body {
    form = Repeat
    repeat = bookshelf_n24_repeat
}

bookshelf_n24_repeat : Repeat {
    collection = bookshelf_n24_of
    item = "s"
    keyBy = Index
    body = bookshelf_n25
}

bookshelf_n24_of : Binding {
    expression = "b.subjects"
    resultType = "List"
    dependencies = ["b.subjects"]
}

bookshelf_n25 : Body {
    form = Call
    call = bookshelf_n25_call
}

bookshelf_n25_call : Call {
    component = ui::kit::kitBadge
    arguments = [bookshelf_n25_a_id, bookshelf_n25_a_facet]
    slots = [bookshelf_n25_children]
}

bookshelf_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "subject"
}

bookshelf_n25_a_facet : Argument {
    parameter = "facet"
    form = Literal
    literal = "subject"
}

bookshelf_n25_children : SlotFill {
    slot = "children"
    content = [bookshelf_n25_text]
}

bookshelf_n25_text : Body {
    form = TextRuns
    runs = bookshelf_n25_runs
}

bookshelf_n25_runs : TextRuns {
    runs = [bookshelf_n25_r0]
}

bookshelf_n25_r0 : Run {
    form = Binding
    binding = bookshelf_n25_r0_v
}

bookshelf_n25_r0_v : Binding {
    expression = "s"
    dependencies = ["s"]
}
