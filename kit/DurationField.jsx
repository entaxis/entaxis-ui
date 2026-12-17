---
summary: A single-line field for a duration, which always needs one, written as a natural number and its unit ms, s, m or h; the draft holds it in milliseconds under its form key. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
args:
  id: Text
  name: Text
  label: Text
  emptyMessage: Text = "{label} holds no duration; write a natural number and its unit ms, s, m or h, such as 90m"
  negativeMessage: Text = "{label} holds {entry}, which is negative; a duration is 0 or more"
  malformedMessage: Text = "{label} holds {entry}, which is no duration; write a natural number and its unit ms, s, m or h, such as 90m"
  aboveMessage: Text = "{label} holds {entry}, which is above {limit}"
  children: html
---
<Text id={id} role="field" control="DurationField" variant="kit-field" label={label} name={name} emptyMessage={emptyMessage} negativeMessage={negativeMessage} malformedMessage={malformedMessage} aboveMessage={aboveMessage}>{children}</Text>
