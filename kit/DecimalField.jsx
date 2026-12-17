---
summary: A single-line field for a decimal number, which always needs one, written as digits with an optional point and at most nine digits after it; the draft holds its canonical numeral under its form key. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
args:
  id: Text
  name: Text
  label: Text
  emptyMessage: Text = "{label} holds no decimal; write digits, optionally a point and digits, such as 12.5"
  negativeMessage: Text = "{label} holds {entry}, which is negative; a decimal is 0 or more"
  malformedMessage: Text = "{label} holds {entry}, which is no decimal; write digits, optionally a point and digits, such as 12.5"
  fractionMessage: Text = "{label} holds {entry}, which has more than {digits} digits after the point"
  aboveMessage: Text = "{label} holds {entry}, which is above {limit}"
  children: html
---
<Text id={id} role="field" control="DecimalField" variant="kit-field" label={label} name={name} emptyMessage={emptyMessage} negativeMessage={negativeMessage} malformedMessage={malformedMessage} fractionMessage={fractionMessage} aboveMessage={aboveMessage}>{children}</Text>
