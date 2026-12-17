---
summary: A required, single-line field for a natural number, written as digits; the draft holds them under its form key. Put the instructions in the body.
args:
  id: Text
  name: Text
  label: Text
  children: html
---
<Text id={id} role="field" control="NaturalField" variant="kit-field" label={label} name={name}>{children}</Text>
