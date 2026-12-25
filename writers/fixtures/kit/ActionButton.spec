spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A button that requests its action when pressed, such as the start or the stop of a run in the page; its variant sets its emphasis as a SubmitButton's does, primary on the accent, secondary on the control color or quiet without a ground. label, when given, is its accessible name in place of its text; it may be left out. pressed, when given, says that what the button chose holds now, such as the one chosen of a group; the button is announced as pressed or not, on the accent while it is, and otherwise as a secondary or a quiet one.
kitActionButton : Component {
    symbol = "ActionButton"
    parameters = [kitActionButton_p_id, kitActionButton_p_variant, kitActionButton_p_label, kitActionButton_p_pressed]
    slots = [kitActionButton_s_children]
    body = kitActionButton_n0
}

kitActionButton_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitActionButton_p_variant : Parameter {
    name = "variant"
    valueType = "Text"
    default = "primary"
}

kitActionButton_p_label : Parameter {
    name = "label"
    valueType = "Option<Text>"
}

kitActionButton_p_pressed : Parameter {
    name = "pressed"
    valueType = "Option<Bool>"
}

kitActionButton_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitActionButton_n0 : Body {
    form = Element
    element = kitActionButton_n0_el
}

kitActionButton_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitActionButton_n0_id
    text = kitActionButton_n0_runs
    pressed = kitActionButton_n0_pressed
    appearance = kitActionButton_n0_app
    semantics = kitActionButton_n0_sem
}

kitActionButton_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitActionButton_n0_runs : TextRuns {
    runs = [kitActionButton_n0_r0]
}

kitActionButton_n0_r0 : Run {
    form = SlotRef
    slot = kitActionButton_n0_r0_slot
}

kitActionButton_n0_r0_slot : SlotRef {
    name = "children"
}

kitActionButton_n0_pressed : Binding {
    expression = "pressed"
    dependencies = ["pressed"]
}

kitActionButton_n0_app : Appearance {
    variant = kitActionButton_n0_variant
    emphasis = kitActionButton_n0_emphasis
}

kitActionButton_n0_variant : TextRuns {
    runs = [kitActionButton_n0_variant_r0]
}

kitActionButton_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-action"
}

kitActionButton_n0_emphasis : TextRuns {
    runs = [kitActionButton_n0_emphasis_r0]
}

kitActionButton_n0_emphasis_r0 : Run {
    form = Binding
    binding = kitActionButton_n0_emphasis_r0_v
}

kitActionButton_n0_emphasis_r0_v : Binding {
    expression = "variant"
    dependencies = ["variant"]
}

kitActionButton_n0_sem : Semantics {
    role = Button
    control = ActionButton
    label = kitActionButton_n0_label
}

kitActionButton_n0_label : TextRuns {
    runs = [kitActionButton_n0_label_r0]
}

kitActionButton_n0_label_r0 : Run {
    form = Binding
    binding = kitActionButton_n0_label_r0_v
}

kitActionButton_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
