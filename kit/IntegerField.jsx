---
summary: A single-line field for a whole number of spec-model/2, which always needs one, written as digits after an optional minus, from -9223372036854775808 to 9223372036854775807; the draft holds it exactly under its form key, for a form whose use is on spec-model/2. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
args:
  id: Text
  name: Text
  label: Text
  emptyMessage: Text = "{label}: no whole number given; write digits, optionally after a minus, such as -12"
  malformedMessage: Text = "{label}: {entry} is no whole number; write digits, optionally after a minus, such as -12"
  belowMessage: Text = "{label}: {entry} is below {limit}"
  aboveMessage: Text = "{label}: {entry} is above {limit}"
  children: html
---
<Text id={id} role="field" control="IntegerField" variant="kit-field" label={label} name={name} emptyMessage={emptyMessage} malformedMessage={malformedMessage} belowMessage={belowMessage} aboveMessage={aboveMessage}>{children}</Text>
