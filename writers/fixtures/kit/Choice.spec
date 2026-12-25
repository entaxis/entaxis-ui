spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One required member of a closed set, none selected at first, or with initial the option of that value, which the choice follows in the data until the person chooses; then a poll never changes it, and changedMessage notes that the data changed under it. It shows every option, or with rows of 1 the chosen one in a list that opens, whose options are plain text. The draft holds the value of the selected option under its form key, with the name of its closed set when closedSet names one, as a member of spec-model/2 needs; for spec-model/1 leave closedSet out.
kitChoice : Component {
    symbol = "Choice"
    parameters = [kitChoice_p_id, kitChoice_p_name, kitChoice_p_label, kitChoice_p_closedSet, kitChoice_p_rows, kitChoice_p_initial, kitChoice_p_changedMessage]
    slots = [kitChoice_s_children]
    body = kitChoice_n0
}

kitChoice_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitChoice_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitChoice_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitChoice_p_closedSet : Parameter {
    name = "closedSet"
    valueType = "Option<Text>"
}

kitChoice_p_rows : Parameter {
    name = "rows"
    valueType = "Option<Natural>"
}

kitChoice_p_initial : Parameter {
    name = "initial"
    valueType = "Option<Text>"
}

kitChoice_p_changedMessage : Parameter {
    name = "changedMessage"
    valueType = "Text"
    default = "{label}: the answer changed on the server since you chose; your choice is kept"
}

kitChoice_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitChoice_n0 : Body {
    form = Element
    element = kitChoice_n0_el
}

kitChoice_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitChoice_n0_id
    field = kitChoice_n0_name
    closedSet = kitChoice_n0_closedSet
    initial = kitChoice_n0_initial
    rows = kitChoice_n0_rows
    appearance = kitChoice_n0_app
    semantics = kitChoice_n0_sem
    children = [kitChoice_n1]
}

kitChoice_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitChoice_n0_name : TextRuns {
    runs = [kitChoice_n0_name_r0]
}

kitChoice_n0_name_r0 : Run {
    form = Binding
    binding = kitChoice_n0_name_r0_v
}

kitChoice_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitChoice_n0_closedSet : TextRuns {
    runs = [kitChoice_n0_closedSet_r0]
}

kitChoice_n0_closedSet_r0 : Run {
    form = Binding
    binding = kitChoice_n0_closedSet_r0_v
}

kitChoice_n0_closedSet_r0_v : Binding {
    expression = "closedSet"
    dependencies = ["closedSet"]
}

kitChoice_n0_initial : Binding {
    expression = "initial"
    dependencies = ["initial"]
}

kitChoice_n0_rows : Binding {
    expression = "rows"
    dependencies = ["rows"]
}

kitChoice_n0_app : Appearance {
    variant = kitChoice_n0_variant
}

kitChoice_n0_variant : TextRuns {
    runs = [kitChoice_n0_variant_r0]
}

kitChoice_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-choice"
}

kitChoice_n0_sem : Semantics {
    role = Choice
    control = Choice
    label = kitChoice_n0_label
    messages = [kitChoice_n0_changedMessage]
}

kitChoice_n0_changedMessage : MessageText {
    code = "changed"
    text = kitChoice_n0_changedMessage_text
}

kitChoice_n0_changedMessage_text : TextRuns {
    runs = [kitChoice_n0_changedMessage_text_r0]
}

kitChoice_n0_changedMessage_text_r0 : Run {
    form = Binding
    binding = kitChoice_n0_changedMessage_text_r0_v
}

kitChoice_n0_changedMessage_text_r0_v : Binding {
    expression = "changedMessage"
    dependencies = ["changedMessage"]
}

kitChoice_n0_label : TextRuns {
    runs = [kitChoice_n0_label_r0]
}

kitChoice_n0_label_r0 : Run {
    form = Binding
    binding = kitChoice_n0_label_r0_v
}

kitChoice_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitChoice_n1 : Body {
    form = SlotRef
    slot = kitChoice_n1_slot
}

kitChoice_n1_slot : SlotRef {
    name = "children"
}
