---
summary: A field of many lines of code, whose draft is its text under its form key, with the markers of a check drawn over that text - each a range from a line and column to a line and column, columns counted in characters, with its severity and message - in its gutter beside the line numbers and in the list of their messages below it, each of which moves the caret to its range. The markers come from the data and change without touching the draft, the caret or the scroll position. With tabIndents true the Tab key inserts indentation and Escape, then Tab, moves on; with false Tab moves the focus. Put the instructions in the body, and how to leave the field where Tab indents; the messages name the list's heading, each severity, and a marker in the list by its severity, line, column and message.
args:
  id: Text
  name: Text
  label: Text
  markers: List<ui::Marker>
  tabIndents: Bool
  headingMessage: Text = "Problems"
  errorMessage: Text = "Error"
  warningMessage: Text = "Warning"
  noteMessage: Text = "Note"
  markerMessage: Text = "{severity} at line {line}, column {column}: {message}"
  children: html
---
<Text id={id} role="field" control="CodeEditor" variant="kit-editor" label={label} name={name} markers={markers} tabIndents={tabIndents} headingMessage={headingMessage} errorMessage={errorMessage} warningMessage={warningMessage} noteMessage={noteMessage} markerMessage={markerMessage}>{children}</Text>
