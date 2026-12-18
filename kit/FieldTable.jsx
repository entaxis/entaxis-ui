---
summary: A labelled collection shown as ruled rows, such as the fields of a type; the first part of each entry stands in a column of the key measure.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-rows" label={label}>{children}</Column>
