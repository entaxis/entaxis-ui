---
summary: A block of lines of code from the data, read only - each line its runs, each run its text and spec's highlight class, colored by the theme's token of that class, a class without one shown as plain code - with the gutter of the line numbers and the markers of a check drawn over the lines, each a place from a line and column to an end line and column, columns counted in characters, with its severity and message, as studio answers spec's diagnostics, and listed below with their messages, each of which scrolls to its range. markers is absent for none; file names the file shown, whose markers alone are drawn. Put a caption in the body; the messages name the list's heading, each severity, and a marker in the list by its severity, line, column and message.
args:
  id: Text
  label: Text
  lines: List<ui::CodeLine>
  markers: Option<List<ui::Marker>>
  file: Option<Text>
  headingMessage: Text = "Problems"
  errorMessage: Text = "Error"
  warningMessage: Text = "Warning"
  noteMessage: Text = "Note"
  markerMessage: Text = "{severity} at line {line}, column {column}: {message}"
  children: html
---
<Text id={id} role="code" control="CodeView" variant="kit-code-view" label={label} lines={lines} markers={markers} file={file} headingMessage={headingMessage} errorMessage={errorMessage} warningMessage={warningMessage} noteMessage={noteMessage} markerMessage={markerMessage}>{children}</Text>
