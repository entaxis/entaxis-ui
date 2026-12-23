---
summary: A TableHeader by whose column the reader sorts the rows of its DataTable, a button. The first press puts the largest number or the latest time first, or the texts from A to Z; the second one turns that round, and the third one gives the order of the data. A row without a value stays last.
args:
  id: Text
  children: html
---
<HeaderCell id={id} sorts={true}>{children}</HeaderCell>
