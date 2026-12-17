---
summary: The label selects a single panel. The first panel starts selected.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="group" control="Tab" variant="kit-tab" label={label}>{children}</Column>
