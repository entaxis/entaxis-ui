spec 0.1

package messages

use ui::{Appearance, Argument, Binding, Body, Call, Choose, Component, Element, EventBinding, Message, MessageText, Parameter, Query, Run, Semantics, SlotFill, TextRuns}

# Every message the runtime shows, in German - the entries a natural, a decimal and a duration field do not take, the names of the parts of a list, a map and an option, a value an entry lacks, a key given twice, the failures of a read and of a form - and a label filled when the page is built.
messages : Component {
    symbol = "Messages"
    parameters = [messages_p_title, messages_p_steps, messages_p_partLabel]
    body = messages_n0
}

messages_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

messages_p_steps : Parameter {
    name = "steps"
    valueType = "Text"
    default = "Schritte"
}

messages_p_partLabel : Parameter {
    name = "partLabel"
    valueType = "Text"
    default = "{label} (Teil)"
}

messages_n0 : Body {
    form = Call
    call = messages_n0_call
}

messages_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [messages_n0_a_id]
    slots = [messages_n0_children]
}

messages_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "messages"
}

messages_n0_children : SlotFill {
    slot = "children"
    content = [messages_n1, messages_n2, messages_n6]
}

messages_n1 : Body {
    form = Call
    call = messages_n1_call
}

messages_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [messages_n1_a_id]
    slots = [messages_n1_children]
}

messages_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

messages_n1_children : SlotFill {
    slot = "children"
    content = [messages_n1_text]
}

messages_n1_text : Body {
    form = TextRuns
    runs = messages_n1_runs
}

messages_n1_runs : TextRuns {
    runs = [messages_n1_r0]
}

messages_n1_r0 : Run {
    form = Binding
    binding = messages_n1_r0_v
}

messages_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

messages_n2 : Body {
    form = Query
    query = messages_n2_query
}

messages_n2_query : Query {
    source = entries
    as = "list"
    body = messages_n3
    messages = [messages_n2_httpMessage, messages_n2_httpTextMessage, messages_n2_httpEmptyMessage, messages_n2_networkMessage, messages_n2_answerMessage, messages_n2_inputMessage]
}

messages_n2_httpMessage : MessageText {
    code = "http"
    text = messages_n2_httpMessage_text
}

messages_n2_httpMessage_text : TextRuns {
    runs = [messages_n2_httpMessage_text_r0]
}

messages_n2_httpMessage_text_r0 : Run {
    form = Literal
    literal = "Lesen mit Status {status} abgewiesen, {code}: {error}"
}

messages_n2_httpTextMessage : MessageText {
    code = "httpText"
    text = messages_n2_httpTextMessage_text
}

messages_n2_httpTextMessage_text : TextRuns {
    runs = [messages_n2_httpTextMessage_text_r0]
}

messages_n2_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "Lesen mit Status {status} abgewiesen: {text}"
}

messages_n2_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = messages_n2_httpEmptyMessage_text
}

messages_n2_httpEmptyMessage_text : TextRuns {
    runs = [messages_n2_httpEmptyMessage_text_r0]
}

messages_n2_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "Lesen mit Status {status} ohne Antworttext abgewiesen"
}

messages_n2_networkMessage : MessageText {
    code = "network"
    text = messages_n2_networkMessage_text
}

messages_n2_networkMessage_text : TextRuns {
    runs = [messages_n2_networkMessage_text_r0]
}

messages_n2_networkMessage_text_r0 : Run {
    form = Literal
    literal = "Netzwerk nicht erreichbar: {reason}"
}

messages_n2_answerMessage : MessageText {
    code = "answer"
    text = messages_n2_answerMessage_text
}

messages_n2_answerMessage_text : TextRuns {
    runs = [messages_n2_answerMessage_text_r0]
}

messages_n2_answerMessage_text_r0 : Run {
    form = Literal
    literal = "Antwort unlesbar: {detail}"
}

messages_n2_inputMessage : MessageText {
    code = "input"
    text = messages_n2_inputMessage_text
}

messages_n2_inputMessage_text : TextRuns {
    runs = [messages_n2_inputMessage_text_r0]
}

messages_n2_inputMessage_text_r0 : Run {
    form = Literal
    literal = "Anfrage nicht gebaut: {detail}"
}

messages_n3 : Body {
    form = Call
    call = messages_n3_call
}

messages_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [messages_n3_a_id]
    slots = [messages_n3_children]
}

messages_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

messages_n3_children : SlotFill {
    slot = "children"
    content = [messages_n4]
}

messages_n4 : Body {
    form = Choose
    choose = messages_n4_choose
}

messages_n4_choose : Choose {
    predicate = messages_n4_test
    thenBody = messages_n5
}

messages_n4_test : Binding {
    expression = "list.phase == Failed"
    resultType = "Bool"
    dependencies = ["list.phase"]
}

messages_n5 : Body {
    form = Call
    call = messages_n5_call
}

messages_n5_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [messages_n5_a_id]
    slots = [messages_n5_children]
}

messages_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

messages_n5_children : SlotFill {
    slot = "children"
    content = [messages_n5_text]
}

messages_n5_text : Body {
    form = TextRuns
    runs = messages_n5_runs
}

messages_n5_runs : TextRuns {
    runs = [messages_n5_r0, messages_n5_r1]
}

messages_n5_r0 : Run {
    form = Literal
    literal = "Lesen fehlgeschlagen: "
}

messages_n5_r1 : Run {
    form = Binding
    binding = messages_n5_r1_v
}

messages_n5_r1_v : Binding {
    expression = "list.error"
    dependencies = ["list.error"]
}

messages_n6 : Body {
    form = Element
    element = messages_n6_el
}

messages_n6_el : Element {
    id = "form"
    kind = Column
    as = "form"
    appearance = messages_n6_app
    semantics = messages_n6_sem
    events = [messages_n6_submit]
    children = [messages_n7, messages_n8, messages_n9, messages_n10, messages_n12, messages_n15, messages_n17, messages_n18]
}

messages_n6_app : Appearance {
    variant = messages_n6_variant
}

messages_n6_variant : TextRuns {
    runs = [messages_n6_variant_r0]
}

messages_n6_variant_r0 : Run {
    form = Literal
    literal = "kit-form"
}

messages_n6_sem : Semantics {
    role = Group
    control = Form
    label = messages_n6_label
    messages = [messages_n6_httpMessage, messages_n6_httpTextMessage, messages_n6_httpEmptyMessage, messages_n6_networkMessage, messages_n6_answerMessage, messages_n6_inputMessage, messages_n6_timeoutMessage, messages_n6_unknownMessage, messages_n6_repeatedMessage]
}

messages_n6_httpMessage : MessageText {
    code = "http"
    text = messages_n6_httpMessage_text
}

messages_n6_httpMessage_text : TextRuns {
    runs = [messages_n6_httpMessage_text_r0]
}

messages_n6_httpMessage_text_r0 : Run {
    form = Literal
    literal = "Senden mit Status {status} abgewiesen, {code}: {error}"
}

messages_n6_httpTextMessage : MessageText {
    code = "httpText"
    text = messages_n6_httpTextMessage_text
}

messages_n6_httpTextMessage_text : TextRuns {
    runs = [messages_n6_httpTextMessage_text_r0]
}

messages_n6_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "Senden mit Status {status} abgewiesen: {text}"
}

messages_n6_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = messages_n6_httpEmptyMessage_text
}

messages_n6_httpEmptyMessage_text : TextRuns {
    runs = [messages_n6_httpEmptyMessage_text_r0]
}

messages_n6_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "Senden mit Status {status} ohne Antworttext abgewiesen"
}

messages_n6_networkMessage : MessageText {
    code = "network"
    text = messages_n6_networkMessage_text
}

messages_n6_networkMessage_text : TextRuns {
    runs = [messages_n6_networkMessage_text_r0]
}

messages_n6_networkMessage_text_r0 : Run {
    form = Literal
    literal = "Netzwerk nicht erreichbar: {reason}"
}

messages_n6_answerMessage : MessageText {
    code = "answer"
    text = messages_n6_answerMessage_text
}

messages_n6_answerMessage_text : TextRuns {
    runs = [messages_n6_answerMessage_text_r0]
}

messages_n6_answerMessage_text_r0 : Run {
    form = Literal
    literal = "Antwort unlesbar: {detail}"
}

messages_n6_inputMessage : MessageText {
    code = "input"
    text = messages_n6_inputMessage_text
}

messages_n6_inputMessage_text : TextRuns {
    runs = [messages_n6_inputMessage_text_r0]
}

messages_n6_inputMessage_text_r0 : Run {
    form = Literal
    literal = "Eingabe nicht gesendet: {detail}"
}

messages_n6_timeoutMessage : MessageText {
    code = "timeout"
    text = messages_n6_timeoutMessage_text
}

messages_n6_timeoutMessage_text : TextRuns {
    runs = [messages_n6_timeoutMessage_text_r0]
}

messages_n6_timeoutMessage_text_r0 : Run {
    form = Literal
    literal = "Keine Antwort; der Ausgang ist unbekannt"
}

messages_n6_unknownMessage : MessageText {
    code = "unknown"
    text = messages_n6_unknownMessage_text
}

messages_n6_unknownMessage_text : TextRuns {
    runs = [messages_n6_unknownMessage_text_r0]
}

messages_n6_unknownMessage_text_r0 : Run {
    form = Literal
    literal = "Es ist nicht bekannt, ob die Anfrage gewirkt hat; vor dem nächsten Senden den Stand prüfen"
}

messages_n6_repeatedMessage : MessageText {
    code = "repeated"
    text = messages_n6_repeatedMessage_text
}

messages_n6_repeatedMessage_text : TextRuns {
    runs = [messages_n6_repeatedMessage_text_r0]
}

messages_n6_repeatedMessage_text_r0 : Run {
    form = Literal
    literal = "Die Anfrage von vorhin ist beantwortet"
}

messages_n6_label : TextRuns {
    runs = [messages_n6_label_r0]
}

messages_n6_label_r0 : Run {
    form = Literal
    literal = "Formular"
}

messages_n6_submit : EventBinding {
    event = Submit
    action = sendEntries
    arguments = [messages_n6_x_args]
    concurrency = Exclusive
}

messages_n6_x_args : Argument {
    parameter = "args"
    form = Binding
    value = messages_n6_x_args_v
}

messages_n6_x_args_v : Binding {
    expression = "form.draft"
    dependencies = ["form.draft"]
}

messages_n7 : Body {
    form = Call
    call = messages_n7_call
}

messages_n7_call : Call {
    component = ui::kit::kitNaturalField
    arguments = [messages_n7_a_id, messages_n7_a_name, messages_n7_a_label, messages_n7_a_aboveMessage]
    slots = [messages_n7_children]
}

messages_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "anzahl"
}

messages_n7_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "anzahl"
}

messages_n7_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Anzahl"
}

messages_n7_a_aboveMessage : Argument {
    parameter = "aboveMessage"
    form = Literal
    literal = "{label}: {entry} liegt über {limit}"
}

messages_n7_children : SlotFill {
    slot = "children"
    content = [messages_n7_text]
}

messages_n7_text : Body {
    form = TextRuns
    runs = messages_n7_runs
}

messages_n7_runs : TextRuns {
    runs = [messages_n7_r0]
}

messages_n7_r0 : Run {
    form = Literal
    literal = "Eine natürliche Zahl"
}

messages_n8 : Body {
    form = Call
    call = messages_n8_call
}

messages_n8_call : Call {
    component = ui::kit::kitDecimalField
    arguments = [messages_n8_a_id, messages_n8_a_name, messages_n8_a_label, messages_n8_a_emptyMessage, messages_n8_a_negativeMessage, messages_n8_a_malformedMessage, messages_n8_a_fractionMessage, messages_n8_a_aboveMessage]
    slots = [messages_n8_children]
}

messages_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "betrag"
}

messages_n8_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "betrag"
}

messages_n8_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Betrag"
}

messages_n8_a_emptyMessage : Argument {
    parameter = "emptyMessage"
    form = Literal
    literal = "{label}: keine Dezimalzahl angegeben"
}

messages_n8_a_negativeMessage : Argument {
    parameter = "negativeMessage"
    form = Literal
    literal = "{label}: {entry} ist negativ"
}

messages_n8_a_malformedMessage : Argument {
    parameter = "malformedMessage"
    form = Literal
    literal = "{label}: {entry} ist keine Dezimalzahl"
}

messages_n8_a_fractionMessage : Argument {
    parameter = "fractionMessage"
    form = Literal
    literal = "{label}: {entry} hat mehr als {digits} Nachkommastellen"
}

messages_n8_a_aboveMessage : Argument {
    parameter = "aboveMessage"
    form = Literal
    literal = "{label}: {entry} liegt über {limit}"
}

messages_n8_children : SlotFill {
    slot = "children"
    content = [messages_n8_text]
}

messages_n8_text : Body {
    form = TextRuns
    runs = messages_n8_runs
}

messages_n8_runs : TextRuns {
    runs = [messages_n8_r0]
}

messages_n8_r0 : Run {
    form = Literal
    literal = "Eine Dezimalzahl, etwa 12.5"
}

messages_n9 : Body {
    form = Call
    call = messages_n9_call
}

messages_n9_call : Call {
    component = ui::kit::kitDurationField
    arguments = [messages_n9_a_id, messages_n9_a_name, messages_n9_a_label, messages_n9_a_emptyMessage, messages_n9_a_negativeMessage, messages_n9_a_malformedMessage, messages_n9_a_aboveMessage]
    slots = [messages_n9_children]
}

messages_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "dauer"
}

messages_n9_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "dauer"
}

messages_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Dauer"
}

messages_n9_a_emptyMessage : Argument {
    parameter = "emptyMessage"
    form = Literal
    literal = "{label}: keine Dauer angegeben"
}

messages_n9_a_negativeMessage : Argument {
    parameter = "negativeMessage"
    form = Literal
    literal = "{label}: {entry} ist negativ"
}

messages_n9_a_malformedMessage : Argument {
    parameter = "malformedMessage"
    form = Literal
    literal = "{label}: {entry} ist keine Dauer mit Einheit"
}

messages_n9_a_aboveMessage : Argument {
    parameter = "aboveMessage"
    form = Literal
    literal = "{label}: {entry} liegt über {limit}"
}

messages_n9_children : SlotFill {
    slot = "children"
    content = [messages_n9_text]
}

messages_n9_text : Body {
    form = TextRuns
    runs = messages_n9_runs
}

messages_n9_runs : TextRuns {
    runs = [messages_n9_r0]
}

messages_n9_r0 : Run {
    form = Literal
    literal = "Eine Dauer mit Einheit, etwa 90m"
}

messages_n10 : Body {
    form = Call
    call = messages_n10_call
}

messages_n10_call : Call {
    component = ui::kit::kitListField
    arguments = [messages_n10_a_id, messages_n10_a_name, messages_n10_a_label, messages_n10_a_addLabel, messages_n10_a_removeLabel, messages_n10_a_itemMessage, messages_n10_a_missingMessage]
    slots = [messages_n10_children]
}

messages_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "schritte"
}

messages_n10_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "schritte"
}

messages_n10_a_label : Argument {
    parameter = "label"
    form = Binding
    value = messages_n10_a_label_v
}

messages_n10_a_label_v : Binding {
    expression = "steps"
    dependencies = ["steps"]
}

messages_n10_a_addLabel : Argument {
    parameter = "addLabel"
    form = Literal
    literal = "Schritt hinzufügen"
}

messages_n10_a_removeLabel : Argument {
    parameter = "removeLabel"
    form = Literal
    literal = "Schritt entfernen"
}

messages_n10_a_itemMessage : Argument {
    parameter = "itemMessage"
    form = Literal
    literal = "{label}, Eintrag {position}"
}

messages_n10_a_missingMessage : Argument {
    parameter = "missingMessage"
    form = Literal
    literal = "{label}: kein Wert angegeben"
}

messages_n10_children : SlotFill {
    slot = "children"
    content = [messages_n11]
}

messages_n11 : Body {
    form = Call
    call = messages_n11_call
}

messages_n11_call : Call {
    component = ui::kit::kitDecimalField
    arguments = [messages_n11_a_id, messages_n11_a_name, messages_n11_a_label, messages_n11_a_emptyMessage, messages_n11_a_negativeMessage, messages_n11_a_malformedMessage, messages_n11_a_fractionMessage, messages_n11_a_aboveMessage]
    slots = [messages_n11_children]
}

messages_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "schritt"
}

messages_n11_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "item"
}

messages_n11_a_label : Argument {
    parameter = "label"
    form = Message
    message = messages_n11_a_label_message
}

messages_n11_a_label_message : Message {
    key = "partLabel"
    arguments = [messages_n11_a_label_message_label]
}

messages_n11_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = messages_n11_a_label_message_label_v
}

messages_n11_a_label_message_label_v : Binding {
    expression = "steps"
    dependencies = ["steps"]
}

messages_n11_a_emptyMessage : Argument {
    parameter = "emptyMessage"
    form = Literal
    literal = "{label}: keine Dezimalzahl angegeben"
}

messages_n11_a_negativeMessage : Argument {
    parameter = "negativeMessage"
    form = Literal
    literal = "{label}: {entry} ist negativ"
}

messages_n11_a_malformedMessage : Argument {
    parameter = "malformedMessage"
    form = Literal
    literal = "{label}: {entry} ist keine Dezimalzahl"
}

messages_n11_a_fractionMessage : Argument {
    parameter = "fractionMessage"
    form = Literal
    literal = "{label}: {entry} hat mehr als {digits} Nachkommastellen"
}

messages_n11_a_aboveMessage : Argument {
    parameter = "aboveMessage"
    form = Literal
    literal = "{label}: {entry} liegt über {limit}"
}

messages_n11_children : SlotFill {
    slot = "children"
    content = [messages_n11_text]
}

messages_n11_text : Body {
    form = TextRuns
    runs = messages_n11_runs
}

messages_n11_runs : TextRuns {
    runs = [messages_n11_r0]
}

messages_n11_r0 : Run {
    form = Literal
    literal = "Ein Schritt"
}

messages_n12 : Body {
    form = Call
    call = messages_n12_call
}

messages_n12_call : Call {
    component = ui::kit::kitMapField
    arguments = [messages_n12_a_id, messages_n12_a_name, messages_n12_a_label, messages_n12_a_addLabel, messages_n12_a_removeLabel, messages_n12_a_keyMessage, messages_n12_a_valueMessage, messages_n12_a_missingMessage, messages_n12_a_duplicateMessage]
    slots = [messages_n12_children]
}

messages_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "bestand"
}

messages_n12_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "bestand"
}

messages_n12_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Bestand"
}

messages_n12_a_addLabel : Argument {
    parameter = "addLabel"
    form = Literal
    literal = "Artikel hinzufügen"
}

messages_n12_a_removeLabel : Argument {
    parameter = "removeLabel"
    form = Literal
    literal = "Artikel entfernen"
}

messages_n12_a_keyMessage : Argument {
    parameter = "keyMessage"
    form = Literal
    literal = "{label}, Schlüssel {position}"
}

messages_n12_a_valueMessage : Argument {
    parameter = "valueMessage"
    form = Literal
    literal = "{label}, Wert {position}"
}

messages_n12_a_missingMessage : Argument {
    parameter = "missingMessage"
    form = Literal
    literal = "{label}: kein Wert angegeben"
}

messages_n12_a_duplicateMessage : Argument {
    parameter = "duplicateMessage"
    form = Literal
    literal = "{label}: der Schlüssel {key} steht doppelt, in den Einträgen {earlier} und {later}"
}

messages_n12_children : SlotFill {
    slot = "children"
    content = [messages_n13, messages_n14]
}

messages_n13 : Body {
    form = Call
    call = messages_n13_call
}

messages_n13_call : Call {
    component = ui::kit::kitTextField
    arguments = [messages_n13_a_id, messages_n13_a_name, messages_n13_a_label, messages_n13_a_required]
    slots = [messages_n13_children]
}

messages_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "artikel"
}

messages_n13_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "key"
}

messages_n13_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Artikel"
}

messages_n13_a_required : Argument {
    parameter = "required"
    form = Binding
    value = messages_n13_a_required_v
}

messages_n13_a_required_v : Binding {
    expression = "false"
}

messages_n13_children : SlotFill {
    slot = "children"
    content = [messages_n13_text]
}

messages_n13_text : Body {
    form = TextRuns
    runs = messages_n13_runs
}

messages_n13_runs : TextRuns {
    runs = [messages_n13_r0]
}

messages_n13_r0 : Run {
    form = Literal
    literal = "Ein Artikel"
}

messages_n14 : Body {
    form = Call
    call = messages_n14_call
}

messages_n14_call : Call {
    component = ui::kit::kitNaturalField
    arguments = [messages_n14_a_id, messages_n14_a_name, messages_n14_a_label, messages_n14_a_aboveMessage]
    slots = [messages_n14_children]
}

messages_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "menge"
}

messages_n14_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "value"
}

messages_n14_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Menge"
}

messages_n14_a_aboveMessage : Argument {
    parameter = "aboveMessage"
    form = Literal
    literal = "{label}: {entry} liegt über {limit}"
}

messages_n14_children : SlotFill {
    slot = "children"
    content = [messages_n14_text]
}

messages_n14_text : Body {
    form = TextRuns
    runs = messages_n14_runs
}

messages_n14_runs : TextRuns {
    runs = [messages_n14_r0]
}

messages_n14_r0 : Run {
    form = Literal
    literal = "Eine Menge"
}

messages_n15 : Body {
    form = Call
    call = messages_n15_call
}

messages_n15_call : Call {
    component = ui::kit::kitOptionalField
    arguments = [messages_n15_a_id, messages_n15_a_name, messages_n15_a_label, messages_n15_a_valueMessage, messages_n15_a_missingMessage]
    slots = [messages_n15_children]
}

messages_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "notiz"
}

messages_n15_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "notiz"
}

messages_n15_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Notiz"
}

messages_n15_a_valueMessage : Argument {
    parameter = "valueMessage"
    form = Literal
    literal = "{label}, Wert"
}

messages_n15_a_missingMessage : Argument {
    parameter = "missingMessage"
    form = Literal
    literal = "{label}: kein Wert angegeben"
}

messages_n15_children : SlotFill {
    slot = "children"
    content = [messages_n16]
}

messages_n16 : Body {
    form = Call
    call = messages_n16_call
}

messages_n16_call : Call {
    component = ui::kit::kitDurationField
    arguments = [messages_n16_a_id, messages_n16_a_name, messages_n16_a_label, messages_n16_a_emptyMessage, messages_n16_a_negativeMessage, messages_n16_a_malformedMessage, messages_n16_a_aboveMessage]
    slots = [messages_n16_children]
}

messages_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "frist"
}

messages_n16_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "value"
}

messages_n16_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Frist"
}

messages_n16_a_emptyMessage : Argument {
    parameter = "emptyMessage"
    form = Literal
    literal = "{label}: keine Dauer angegeben"
}

messages_n16_a_negativeMessage : Argument {
    parameter = "negativeMessage"
    form = Literal
    literal = "{label}: {entry} ist negativ"
}

messages_n16_a_malformedMessage : Argument {
    parameter = "malformedMessage"
    form = Literal
    literal = "{label}: {entry} ist keine Dauer mit Einheit"
}

messages_n16_a_aboveMessage : Argument {
    parameter = "aboveMessage"
    form = Literal
    literal = "{label}: {entry} liegt über {limit}"
}

messages_n16_children : SlotFill {
    slot = "children"
    content = [messages_n16_text]
}

messages_n16_text : Body {
    form = TextRuns
    runs = messages_n16_runs
}

messages_n16_runs : TextRuns {
    runs = [messages_n16_r0]
}

messages_n16_r0 : Run {
    form = Literal
    literal = "Eine Frist"
}

messages_n17 : Body {
    form = Call
    call = messages_n17_call
}

messages_n17_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [messages_n17_a_id]
    slots = [messages_n17_children]
}

messages_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "senden"
}

messages_n17_children : SlotFill {
    slot = "children"
    content = [messages_n17_text]
}

messages_n17_text : Body {
    form = TextRuns
    runs = messages_n17_runs
}

messages_n17_runs : TextRuns {
    runs = [messages_n17_r0]
}

messages_n17_r0 : Run {
    form = Literal
    literal = "Senden"
}

messages_n18 : Body {
    form = Call
    call = messages_n18_call
}

messages_n18_call : Call {
    component = ui::kit::kitStack
    arguments = [messages_n18_a_id]
    slots = [messages_n18_children]
}

messages_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "answer"
}

messages_n18_children : SlotFill {
    slot = "children"
    content = [messages_n19]
}

messages_n19 : Body {
    form = Choose
    choose = messages_n19_choose
}

messages_n19_choose : Choose {
    predicate = messages_n19_test
    thenBody = messages_n20
}

messages_n19_test : Binding {
    expression = "form.phase == Failed"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

messages_n20 : Body {
    form = Choose
    choose = messages_n20_choose
}

messages_n20_choose : Choose {
    predicate = messages_n20_test
    thenBody = messages_n21
    elseBody = messages_n22
}

messages_n20_test : Binding {
    expression = "form.note != \"\""
    resultType = "Bool"
    dependencies = ["form.note"]
}

messages_n21 : Body {
    form = Call
    call = messages_n21_call
}

messages_n21_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [messages_n21_a_id]
    slots = [messages_n21_children]
}

messages_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unknown"
}

messages_n21_children : SlotFill {
    slot = "children"
    content = [messages_n21_text]
}

messages_n21_text : Body {
    form = TextRuns
    runs = messages_n21_runs
}

messages_n21_runs : TextRuns {
    runs = [messages_n21_r0, messages_n21_r1, messages_n21_r2, messages_n21_r3]
}

messages_n21_r0 : Run {
    form = Binding
    binding = messages_n21_r0_v
}

messages_n21_r0_v : Binding {
    expression = "form.note"
    dependencies = ["form.note"]
}

messages_n21_r1 : Run {
    form = Literal
    literal = " ("
}

messages_n21_r2 : Run {
    form = Binding
    binding = messages_n21_r2_v
}

messages_n21_r2_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

messages_n21_r3 : Run {
    form = Literal
    literal = ")"
}

messages_n22 : Body {
    form = Call
    call = messages_n22_call
}

messages_n22_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [messages_n22_a_id]
    slots = [messages_n22_children]
}

messages_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
}

messages_n22_children : SlotFill {
    slot = "children"
    content = [messages_n22_text]
}

messages_n22_text : Body {
    form = TextRuns
    runs = messages_n22_runs
}

messages_n22_runs : TextRuns {
    runs = [messages_n22_r0, messages_n22_r1]
}

messages_n22_r0 : Run {
    form = Literal
    literal = "Senden fehlgeschlagen: "
}

messages_n22_r1 : Run {
    form = Binding
    binding = messages_n22_r1_v
}

messages_n22_r1_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}
