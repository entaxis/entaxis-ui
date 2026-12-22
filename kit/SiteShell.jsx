---
summary: The frame of a page of a site, a PageHeader over the whole width that holds the Brand, a PageNav of TextLinks, the one to the page itself underlined, and what stands at its end; then the PageMain and the PageFooter in a centered column. Its panels rule off their PanelHeader and their PanelFooter.
args:
  id: Text
  children: html
---
<Column id={id} role="group" variant="kit-site">{children}</Column>
