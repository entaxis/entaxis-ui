spec 0.1

# The transport of the synthetic editor screen Editor.jsx
# (records/console-design.md D105 to D109): GET _/editor/check, the markers
# of the last check of a source and the findings of its notes, and POST
# _/editor/source, the submission of the form whose draft holds both texts.
# As console/console.spec, it is library source in spec 0.1 and checks with
# `.model/` alone: no JSX form writes a route or a use.

use ui::{Action, HttpRoutePlan, HttpUse, Parameter}

# How grave a finding of the notes is: two of the severities of a marker.
type FindingLevel = Error | Warning

# A place in the notes, of the fields of ui::TextPosition.
type FindingPlace {
    line : Natural
    column : Natural
}

# A finding of the check of the notes: a record of the fields of ui::Marker
# and a code of its own, which a CodeEditor draws as a marker, leaving the
# code unread (D105).
type Finding {
    code : Text
    from : FindingPlace
    to : FindingPlace
    severity : FindingLevel
    message : Text
}

# The check of a source, as GET _/editor/check answers it: the markers of
# the source, as spec's diagnostics place them, and the findings of the
# notes.
type EditorCheck {
    markers : List<ui::Marker> = []
    findings : List<Finding> = []
}

# What POST _/editor/source answers: the revision the texts were saved as.
type EditorSaved {
    revision : Natural = 0
}

editorCheckRoute : HttpRoutePlan {
    name = "check"
    method = "GET"
    path = "_/editor/check"
}

editorSourceRoute : HttpRoutePlan {
    name = "source"
    method = "POST"
    path = "_/editor/source"
    body = ["args"]
    records = ["args"]
}

editorCheck : HttpUse {
    name = "check"
    query = true
    opening = false
    route = editorCheckRoute
    answer = "EditorCheck"
    refresh = 2s
    after = [editorSource]
}

editorSource : HttpUse {
    name = "source"
    query = false
    fields = ["args"]
    opening = false
    route = editorSourceRoute
    answer = "EditorSaved"
    timeout = 10s
}

saveSource : Action {
    name = "saveSource"
    parameters = [saveSource_args]
    transport = editorSource
}

saveSource_args : Parameter {
    name = "args"
    valueType = "Map<Text, Value>"
}
