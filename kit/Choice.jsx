---
summary: One required member of a closed set, none selected at first; the draft holds the value of the selected option under its form key.
args:
  id: Text
  name: Text
  label: Text
  children: html
---
<Column id={id} role="choice" control="Choice" variant="kit-choice" label={label} name={name}>{children}</Column>
