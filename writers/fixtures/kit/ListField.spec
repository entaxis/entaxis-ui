spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A list of values the person adds and removes, empty at first; each item is the control in the body, named item, and the draft holds the list of their values in their order under the form key. Put the control of one item in the body; addLabel and removeLabel are the texts of the buttons that add an item and remove one, itemMessage names an item in a message by the list's label and its position, and missingMessage an item without its value.
kitListField : Component {
    symbol = "ListField"
    parameters = [kitListField_p_id, kitListField_p_name, kitListField_p_label, kitListField_p_addLabel, kitListField_p_removeLabel, kitListField_p_itemMessage, kitListField_p_missingMessage]
    slots = [kitListField_s_children]
    body = kitListField_n0
}

kitListField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitListField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitListField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitListField_p_addLabel : Parameter {
    name = "addLabel"
    valueType = "Text"
    default = "Add"
}

kitListField_p_removeLabel : Parameter {
    name = "removeLabel"
    valueType = "Text"
    default = "Remove"
}

kitListField_p_itemMessage : Parameter {
    name = "itemMessage"
    valueType = "Text"
    default = "{label} item {position}"
}

kitListField_p_missingMessage : Parameter {
    name = "missingMessage"
    valueType = "Text"
    default = "{label}: no value given"
}

kitListField_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitListField_n0 : Body {
    form = Element
    element = kitListField_n0_el
}

kitListField_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitListField_n0_id
    field = kitListField_n0_name
    appearance = kitListField_n0_app
    semantics = kitListField_n0_sem
    children = [kitListField_n1]
}

kitListField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitListField_n0_name : TextRuns {
    runs = [kitListField_n0_name_r0]
}

kitListField_n0_name_r0 : Run {
    form = Binding
    binding = kitListField_n0_name_r0_v
}

kitListField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitListField_n0_app : Appearance {
    variant = kitListField_n0_variant
}

kitListField_n0_variant : TextRuns {
    runs = [kitListField_n0_variant_r0]
}

kitListField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-list"
}

kitListField_n0_sem : Semantics {
    role = Group
    control = ListField
    label = kitListField_n0_label
    addLabel = kitListField_n0_addLabel
    removeLabel = kitListField_n0_removeLabel
    messages = [kitListField_n0_itemMessage, kitListField_n0_missingMessage]
}

kitListField_n0_itemMessage : MessageText {
    code = "item"
    text = kitListField_n0_itemMessage_text
}

kitListField_n0_itemMessage_text : TextRuns {
    runs = [kitListField_n0_itemMessage_text_r0]
}

kitListField_n0_itemMessage_text_r0 : Run {
    form = Binding
    binding = kitListField_n0_itemMessage_text_r0_v
}

kitListField_n0_itemMessage_text_r0_v : Binding {
    expression = "itemMessage"
    dependencies = ["itemMessage"]
}

kitListField_n0_missingMessage : MessageText {
    code = "missing"
    text = kitListField_n0_missingMessage_text
}

kitListField_n0_missingMessage_text : TextRuns {
    runs = [kitListField_n0_missingMessage_text_r0]
}

kitListField_n0_missingMessage_text_r0 : Run {
    form = Binding
    binding = kitListField_n0_missingMessage_text_r0_v
}

kitListField_n0_missingMessage_text_r0_v : Binding {
    expression = "missingMessage"
    dependencies = ["missingMessage"]
}

kitListField_n0_label : TextRuns {
    runs = [kitListField_n0_label_r0]
}

kitListField_n0_label_r0 : Run {
    form = Binding
    binding = kitListField_n0_label_r0_v
}

kitListField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitListField_n0_addLabel : TextRuns {
    runs = [kitListField_n0_addLabel_r0]
}

kitListField_n0_addLabel_r0 : Run {
    form = Binding
    binding = kitListField_n0_addLabel_r0_v
}

kitListField_n0_addLabel_r0_v : Binding {
    expression = "addLabel"
    dependencies = ["addLabel"]
}

kitListField_n0_removeLabel : TextRuns {
    runs = [kitListField_n0_removeLabel_r0]
}

kitListField_n0_removeLabel_r0 : Run {
    form = Binding
    binding = kitListField_n0_removeLabel_r0_v
}

kitListField_n0_removeLabel_r0_v : Binding {
    expression = "removeLabel"
    dependencies = ["removeLabel"]
}

kitListField_n1 : Body {
    form = SlotRef
    slot = kitListField_n1_slot
}

kitListField_n1_slot : SlotRef {
    name = "children"
}
