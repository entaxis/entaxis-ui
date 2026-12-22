---
summary: A row a person opens; its first part is the RowHead, which always shows, and the rest shows while the row is open.
args:
  id: Text
  children: html
---
<Column id={id} role="group" control="Disclosure" variant="kit-open-row">{children}</Column>
