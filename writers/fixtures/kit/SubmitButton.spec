spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Request submission of the containing form.
kitSubmitButton : Component {
    symbol = "SubmitButton"
    parameters = [kitSubmitButton_p_id]
    slots = [kitSubmitButton_s_children]
    body = kitSubmitButton_n0
}

kitSubmitButton_p_id : Parameter {
    name = "id"
    valueType = "Text"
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
}

kitSubmitButton_n0_variant : TextRuns {
    runs = [kitSubmitButton_n0_variant_r0]
}

kitSubmitButton_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-submit"
}

kitSubmitButton_n0_sem : Semantics {
    role = Button
    control = SubmitButton
}
