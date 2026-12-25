spec 0.1

# The transport of the synthetic editor screen Editor.jsx
# (records/console-design.md D129 to D136): GET _/editor/check, the source
# and its last check in the shapes entaxis-studio answers them (its
# ui/studio.spec and src/source.rs, branch model2), with the caption and the
# markers of the notes, POST _/editor/hold, POST _/editor/source, the submission of the
# form whose draft holds the caption and both texts, and POST _/editor/find, which
# the form that finds a word sends as the person changes it
# (records/page-decisions.md D246). As console/console.spec,
# it is library source in spec 0.1 and checks with `.model/` alone: no JSX
# form writes a route or a use.

use ui::{Action, HttpRoutePlan, HttpUse, Parameter}

# The lines and columns of a place, from 1, columns in characters: studio's
# Position.
type Position {
    line : Natural
    column : Natural
    endLine : Natural
    endColumn : Natural
}

# A line of the source a place lies on, its number and its text: studio's,
# beside a place whose file could be read.
type PlaceLine {
    line : Natural
    text : Text
}

# A span of spec's with its range, its text and its lines where its file
# could be read: studio's Place, which a CodeEditor and a CodeView read as a
# ui::MarkerSpan (D134). The page holds an answer to its declared type, a
# key the type does not name refused (D109), so the type names each key
# studio's place carries, the ones a marker leaves unread too.
type Place {
    file : Text
    start : Natural
    end : Natural
    at : Option<Position>
    text : Text = ""
    lines : List<PlaceLine> = []
}

# A diagnostic of spec's: studio's, which a CodeEditor and a CodeView draw as
# a ui::Marker, its code and its rendering unread (D134).
type Diagnostic {
    severity : Text
    code : Text
    message : Text
    rendered : Text = ""
    span : Option<Place>
}

# A run of a line, its text and spec's highlight class, none between two
# tokens: studio's, a ui::CodeRun (D135).
type SourceRun {
    text : Text
    class : Option<Text>
}

# A line of a source, its number and its runs: studio's, a ui::CodeLine.
type SourceLine {
    line : Natural
    runs : List<SourceRun> = []
}

# A source file as studio's GET _/studio/sources/{index} answers it.
type SourceFile {
    index : Natural = 0
    path : Text
    text : Text
    lines : List<SourceLine> = []
}

# A part of a source a word can be looked for in, by its name and its title.
type SourcePart {
    name : Text
    title : Text
    check identity(name)
}

# The check of a source, as GET _/editor/check answers it: the caption, the
# source with its lines, spec's diagnostics, and the markers of the notes, the
# verdict so far, whether the source is held, the parts of the source and the
# part a word is looked for in at first.
type EditorCheck {
    caption : Text = ""
    source : SourceFile
    diagnostics : List<Diagnostic> = []
    notes : List<ui::Marker> = []
    verdict : Text = ""
    held : Bool = false
    parts : List<SourcePart> = []
    part : Text = ""
}

# What POST _/editor/find answers: the word and how many lines hold it.
type EditorFound {
    word : Text = ""
    lines : Natural = 0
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
    after = [editorSource, editorHold, editorFind]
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

editorHoldRoute : HttpRoutePlan {
    name = "hold"
    method = "POST"
    path = "_/editor/hold"
}

editorHold : HttpUse {
    name = "hold"
    query = false
    opening = false
    route = editorHoldRoute
    answer = "EditorSaved"
}

editorFindRoute : HttpRoutePlan {
    name = "find"
    method = "POST"
    path = "_/editor/find"
    body = ["args"]
    records = ["args"]
}

editorFind : HttpUse {
    name = "find"
    query = false
    fields = ["args"]
    opening = false
    route = editorFindRoute
    answer = "EditorFound"
    timeout = 10s
}

findWord : Action {
    name = "findWord"
    parameters = [findWord_args]
    transport = editorFind
}

findWord_args : Parameter {
    name = "args"
    valueType = "Map<Text, Value>"
}

holdSource : Action {
    name = "holdSource"
    transport = editorHold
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
