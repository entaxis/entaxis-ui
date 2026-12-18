spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Request submission of the containing form; its variant sets its emphasis, primary on the accent, secondary on the control color as any other button, or quiet without a ground. label, when given, is its accessible name in place of its text, which it begins with, such as the row of a table that the button acts on; it may be left out.
kitSubmitButton : Component {
    symbol = "SubmitButton"
    parameters = [kitSubmitButton_p_id, kitSubmitButton_p_variant, kitSubmitButton_p_label]
    slots = [kitSubmitButton_s_children]
    body = kitSubmitButton_n0
}

kitSubmitButton_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSubmitButton_p_variant : Parameter {
    name = "variant"
    valueType = "Text"
    default = "primary"
}

kitSubmitButton_p_label : Parameter {
    name = "label"
    valueType = "Option<Text>"
}

kitSubmitButton_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitSubmitButton_n0 : Body {
    form = Element
    element = kitSubmitButton_n0_el
}

kitSubmitButton_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitSubmitButton_n0_id
    text = kitSubmitButton_n0_runs
    appearance = kitSubmitButton_n0_app
    semantics = kitSubmitButton_n0_sem
}

kitSubmitButton_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSubmitButton_n0_runs : TextRuns {
    runs = [kitSubmitButton_n0_r0]
}

kitSubmitButton_n0_r0 : Run {
    form = SlotRef
    slot = kitSubmitButton_n0_r0_slot
}

kitSubmitButton_n0_r0_slot : SlotRef {
    name = "children"
}

kitSubmitButton_n0_app : Appearance {
    variant = kitSubmitButton_n0_variant
    emphasis = kitSubmitButton_n0_emphasis
}

kitSubmitButton_n0_variant : TextRuns {
    runs = [kitSubmitButton_n0_variant_r0]
}

kitSubmitButton_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-submit"
}

kitSubmitButton_n0_emphasis : TextRuns {
    runs = [kitSubmitButton_n0_emphasis_r0]
}

kitSubmitButton_n0_emphasis_r0 : Run {
    form = Binding
    binding = kitSubmitButton_n0_emphasis_r0_v
}

kitSubmitButton_n0_emphasis_r0_v : Binding {
    expression = "variant"
    dependencies = ["variant"]
}

kitSubmitButton_n0_sem : Semantics {
    role = Button
    control = SubmitButton
    label = kitSubmitButton_n0_label
}

kitSubmitButton_n0_label : TextRuns {
    runs = [kitSubmitButton_n0_label_r0]
}

kitSubmitButton_n0_label_r0 : Run {
    form = Binding
    binding = kitSubmitButton_n0_label_r0_v
}

kitSubmitButton_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
