---
summary: A required, single-line field for a natural number, written as digits; the draft holds them under its form key. Put the instructions in the body; aboveMessage names a number above the largest natural, by its label and the entry.
args:
  id: Text
  name: Text
  label: Text
  aboveMessage: Text = "{label} holds {entry}, which is above {limit}"
  children: html
---
<Text id={id} role="field" control="NaturalField" variant="kit-field" label={label} name={name} aboveMessage={aboveMessage}>{children}</Text>
