---
summary: One line a run in the page wrote, as code; stream, the line's stream, tones it, standard error as an error and the host's channel as a warning.
args:
  id: Text
  stream: Value = "Stdout"
  children: html
---
<Text id={id} role="code" variant="kit-run-line" tone={stream} tones="Stderr=error, Channel=warn, *=neutral">{children}</Text>
