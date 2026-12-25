---
summary: A text field, required unless required is false; the draft holds its text under its form key. It has one line, or with rows that many, and then takes line breaks. Put the instructions in the body. Given initial, the draft starts from that text of the data and follows it until the person edits it; then a poll never overwrites it, and changedMessage notes that the data changed under it.
args:
  id: Text
  name: Text
  label: Text
  required: Bool
  rows: Option<Natural>
  initial: Option<Text>
  changedMessage: Text = "{label}: the text changed on the server since you began editing; your draft is kept"
  children: html
---
<Text id={id} role="field" control="TextField" variant="kit-field" label={label} name={name} required={required} rows={rows} initial={initial} changedMessage={changedMessage}>{children}</Text>
