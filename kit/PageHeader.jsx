---
summary: The banner of a page, before its PageMain, which holds what every page of the site begins with; a page with a PageHeader has a PageMain.
args:
  id: Text
  children: html
---
<Column id={id} role="header" variant="kit-header">{children}</Column>
