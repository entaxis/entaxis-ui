---
summary: Rows and the Filter components that choose which of them show, with a FilterCount that says how many do. A row is an item of the list, or a row of the table, it holds. It shows while it holds every value chosen, each as a Badge of that facet. Without scripts every row shows and the filters are gone.
args:
  id: Text
  children: html
---
<Column id={id} role="group" control="Filtered" variant="kit-filtered">{children}</Column>
