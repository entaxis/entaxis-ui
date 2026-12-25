---
summary: A button that copies a text, such as a command, and says beside it that it did. Where the browser does not let the page copy, refusedMessage says so with the text, so that the reader can take it by hand. label, when given, is its accessible name in place of its text; it may be left out.
args:
  id: Text
  value: Text
  label: Option<Text>
  copiedMessage: Text = "Copied"
  refusedMessage: Text = "Not copied: {text}"
  children: html
---
<Text id={id} role="button" control="CopyButton" variant="kit-copy" value={value} label={label} copiedMessage={copiedMessage} refusedMessage={refusedMessage}>{children}</Text>
