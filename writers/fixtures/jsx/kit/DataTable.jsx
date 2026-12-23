---
summary: A table of rows and columns; its first child may be its TableCaption, then TableRow elements of TableHeader and TableCell components. Leading rows of header cells head the columns; a header cell in another row heads its row. While it has no other row it shows emptyMessage in their place.
args:
  id: Text
  emptyMessage: Text = "No entries"
  children: html
---
<Table id={id} emptyMessage={emptyMessage}>{children}</Table>
