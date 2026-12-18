---
summary: A field of many lines of code, whose draft is its text under its form key, with the markers of a check drawn over that text - each a place from a line and column to an end line and column, columns counted in characters, with its severity and message, as studio answers spec's diagnostics - in its gutter beside the line numbers and in the list of their messages below it, each of which moves the caret to its range. The markers come from the data and change without touching the draft, the caret or the scroll position; markers is absent for none, and file names the file shown, whose markers alone are drawn. Given lines of runs with spec's highlight classes, the text is highlighted where a line is as the data has it. Given initial, the draft starts from that text of the data and follows it until the person edits it; then a poll never overwrites it, and changedMessage notes that the data changed under it. With tabIndents true the Tab key inserts indentation and Escape, then Tab, moves on; with false Tab moves the focus. Put the instructions in the body, and how to leave the field where Tab indents; the messages name the list's heading, each severity, and a marker in the list by its severity, line, column and message.
args:
  id: Text
  name: Text
  label: Text
  markers: Option<List<ui::Marker>>
  lines: Option<List<ui::CodeLine>>
  file: Option<Text>
  initial: Option<Text>
  tabIndents: Bool
  headingMessage: Text = "Problems"
  errorMessage: Text = "Error"
  warningMessage: Text = "Warning"
  noteMessage: Text = "Note"
  markerMessage: Text = "{severity} at line {line}, column {column}: {message}"
  changedMessage: Text = "{label}: the text changed on the server since you began editing; your draft is kept"
  children: html
---
<Text id={id} role="field" control="CodeEditor" variant="kit-editor" label={label} name={name} markers={markers} tabIndents={tabIndents} lines={lines} file={file} initial={initial} headingMessage={headingMessage} errorMessage={errorMessage} warningMessage={warningMessage} noteMessage={noteMessage} markerMessage={markerMessage} changedMessage={changedMessage}>{children}</Text>
