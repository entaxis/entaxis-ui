spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A map of distinct keys to values the person adds and removes, empty at first; each entry is the controls in the body, named key and value, and the draft holds the list of the entries, each its key and value, in their order under the form key. Put the controls of one entry in the body; addLabel and removeLabel are the texts of the buttons that add an entry and remove one, keyMessage and valueMessage name an entry's key and value in a message by the map's label and the entry's position, missingMessage an entry without one, and duplicateMessage a key two entries hold.
kitMapField : Component {
    symbol = "MapField"
    parameters = [kitMapField_p_id, kitMapField_p_name, kitMapField_p_label, kitMapField_p_addLabel, kitMapField_p_removeLabel, kitMapField_p_keyMessage, kitMapField_p_valueMessage, kitMapField_p_missingMessage, kitMapField_p_duplicateMessage]
    slots = [kitMapField_s_children]
    body = kitMapField_n0
}

kitMapField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitMapField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitMapField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitMapField_p_addLabel : Parameter {
    name = "addLabel"
    valueType = "Text"
    default = "Add"
}

kitMapField_p_removeLabel : Parameter {
    name = "removeLabel"
    valueType = "Text"
    default = "Remove"
}

kitMapField_p_keyMessage : Parameter {
    name = "keyMessage"
    valueType = "Text"
    default = "{label} key {position}"
}

kitMapField_p_valueMessage : Parameter {
    name = "valueMessage"
    valueType = "Text"
    default = "{label} value {position}"
}

kitMapField_p_missingMessage : Parameter {
    name = "missingMessage"
    valueType = "Text"
    default = "{label}: no value given"
}

kitMapField_p_duplicateMessage : Parameter {
    name = "duplicateMessage"
    valueType = "Text"
    default = "{label}: the key {key} is given twice, in entries {earlier} and {later}; a map's keys are distinct"
}

kitMapField_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitMapField_n0 : Body {
    form = Element
    element = kitMapField_n0_el
}

kitMapField_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitMapField_n0_id
    field = kitMapField_n0_name
    appearance = kitMapField_n0_app
    semantics = kitMapField_n0_sem
    children = [kitMapField_n1]
}

kitMapField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitMapField_n0_name : TextRuns {
    runs = [kitMapField_n0_name_r0]
}

kitMapField_n0_name_r0 : Run {
    form = Binding
    binding = kitMapField_n0_name_r0_v
}

kitMapField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitMapField_n0_app : Appearance {
    variant = kitMapField_n0_variant
}

kitMapField_n0_variant : TextRuns {
    runs = [kitMapField_n0_variant_r0]
}

kitMapField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-map"
}

kitMapField_n0_sem : Semantics {
    role = Group
    control = MapField
    label = kitMapField_n0_label
    addLabel = kitMapField_n0_addLabel
    removeLabel = kitMapField_n0_removeLabel
    messages = [kitMapField_n0_keyMessage, kitMapField_n0_valueMessage, kitMapField_n0_missingMessage, kitMapField_n0_duplicateMessage]
}

kitMapField_n0_keyMessage : MessageText {
    code = "key"
    text = kitMapField_n0_keyMessage_text
}

kitMapField_n0_keyMessage_text : TextRuns {
    runs = [kitMapField_n0_keyMessage_text_r0]
}

kitMapField_n0_keyMessage_text_r0 : Run {
    form = Binding
    binding = kitMapField_n0_keyMessage_text_r0_v
}

kitMapField_n0_keyMessage_text_r0_v : Binding {
    expression = "keyMessage"
    dependencies = ["keyMessage"]
}

kitMapField_n0_valueMessage : MessageText {
    code = "value"
    text = kitMapField_n0_valueMessage_text
}

kitMapField_n0_valueMessage_text : TextRuns {
    runs = [kitMapField_n0_valueMessage_text_r0]
}

kitMapField_n0_valueMessage_text_r0 : Run {
    form = Binding
    binding = kitMapField_n0_valueMessage_text_r0_v
}

kitMapField_n0_valueMessage_text_r0_v : Binding {
    expression = "valueMessage"
    dependencies = ["valueMessage"]
}

kitMapField_n0_missingMessage : MessageText {
    code = "missing"
    text = kitMapField_n0_missingMessage_text
}

kitMapField_n0_missingMessage_text : TextRuns {
    runs = [kitMapField_n0_missingMessage_text_r0]
}

kitMapField_n0_missingMessage_text_r0 : Run {
    form = Binding
    binding = kitMapField_n0_missingMessage_text_r0_v
}

kitMapField_n0_missingMessage_text_r0_v : Binding {
    expression = "missingMessage"
    dependencies = ["missingMessage"]
}

kitMapField_n0_duplicateMessage : MessageText {
    code = "duplicate"
    text = kitMapField_n0_duplicateMessage_text
}

kitMapField_n0_duplicateMessage_text : TextRuns {
    runs = [kitMapField_n0_duplicateMessage_text_r0]
}

kitMapField_n0_duplicateMessage_text_r0 : Run {
    form = Binding
    binding = kitMapField_n0_duplicateMessage_text_r0_v
}

kitMapField_n0_duplicateMessage_text_r0_v : Binding {
    expression = "duplicateMessage"
    dependencies = ["duplicateMessage"]
}

kitMapField_n0_label : TextRuns {
    runs = [kitMapField_n0_label_r0]
}

kitMapField_n0_label_r0 : Run {
    form = Binding
    binding = kitMapField_n0_label_r0_v
}

kitMapField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitMapField_n0_addLabel : TextRuns {
    runs = [kitMapField_n0_addLabel_r0]
}

kitMapField_n0_addLabel_r0 : Run {
    form = Binding
    binding = kitMapField_n0_addLabel_r0_v
}

kitMapField_n0_addLabel_r0_v : Binding {
    expression = "addLabel"
    dependencies = ["addLabel"]
}

kitMapField_n0_removeLabel : TextRuns {
    runs = [kitMapField_n0_removeLabel_r0]
}

kitMapField_n0_removeLabel_r0 : Run {
    form = Binding
    binding = kitMapField_n0_removeLabel_r0_v
}

kitMapField_n0_removeLabel_r0_v : Binding {
    expression = "removeLabel"
    dependencies = ["removeLabel"]
}

kitMapField_n1 : Body {
    form = SlotRef
    slot = kitMapField_n1_slot
}

kitMapField_n1_slot : SlotRef {
    name = "children"
}
