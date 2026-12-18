---
summary: The banner of a page, before its PageMain, which holds what every page of the site begins with, its first part, such as its Brand or title, at the start of the row and the rest at its end; a page with a PageHeader has a PageMain.
args:
  id: Text
  children: html
---
<Row id={id} role="header" variant="kit-header">{children}</Row>
