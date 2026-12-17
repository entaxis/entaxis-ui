---
summary: A single-line text field, required unless required is false; the draft holds its text under its form key. Put the instructions in the body.
args:
  id: Text
  name: Text
  label: Text
  required: Bool
  children: html
---
<Text id={id} role="field" control="TextField" variant="kit-field" label={label} name={name} required={required}>{children}</Text>
