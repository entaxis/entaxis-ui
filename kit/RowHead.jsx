---
summary: The head of an OpenRow, a title, then a line about it, then badges, on one line; pressing it opens the row. It holds texts and pictures, no link and no control.
args:
  id: Text
  children: html
---
<Column id={id} role="group" control="Summary" variant="kit-row-head">{children}</Column>
