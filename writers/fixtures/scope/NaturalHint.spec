spec 0.1

package scope

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Run, SlotFill, TextRuns}

# A hint while the input its caller passes takes a natural number.
naturalHint : Component {
    symbol = "NaturalHint"
    parameters = [naturalHint_p_input]
    body = naturalHint_n0
}

naturalHint_p_input : Parameter {
    name = "input"
    valueType = "ui::ServiceInput"
}

naturalHint_n0 : Body {
    form = Call
    call = naturalHint_n0_call
}

naturalHint_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [naturalHint_n0_a_id]
    slots = [naturalHint_n0_children]
}

naturalHint_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "hint"
}

naturalHint_n0_children : SlotFill {
    slot = "children"
    content = [naturalHint_n1]
}

naturalHint_n1 : Body {
    form = Choose
    choose = naturalHint_n1_choose
}

naturalHint_n1_choose : Choose {
    predicate = naturalHint_n1_test
    thenBody = naturalHint_n2
}

naturalHint_n1_test : Binding {
    expression = "input.kind == Natural"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

naturalHint_n2 : Body {
    form = Call
    call = naturalHint_n2_call
}

naturalHint_n2_call : Call {
    component = ui::kit::kitParagraph
    arguments = [naturalHint_n2_a_id]
    slots = [naturalHint_n2_children]
}

naturalHint_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "natural"
}

naturalHint_n2_children : SlotFill {
    slot = "children"
    content = [naturalHint_n2_text]
}

naturalHint_n2_text : Body {
    form = TextRuns
    runs = naturalHint_n2_runs
}

naturalHint_n2_runs : TextRuns {
    runs = [naturalHint_n2_r0]
}

naturalHint_n2_r0 : Run {
    form = Literal
    literal = "Digits only"
}
