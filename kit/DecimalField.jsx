---
summary: A single-line field for a decimal number, which always needs one, written as digits with an optional point and at most nine digits after it; the draft holds its canonical numeral under its form key. Put the instructions in the body.
args:
  id: Text
  name: Text
  label: Text
  children: html
---
<Text id={id} role="field" control="DecimalField" variant="kit-field" label={label} name={name}>{children}</Text>
