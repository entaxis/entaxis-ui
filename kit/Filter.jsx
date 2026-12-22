---
summary: A choice of one value of a facet of the rows of the Filtered it stands in; its children are FilterOption components, the first one chosen until the person chooses.
args:
  id: Text
  label: Text
  facet: Text
  children: html
---
<Column id={id} role="group" control="Filter" variant="kit-filter" label={label} facet={facet}>{children}</Column>
