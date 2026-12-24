---
summary: A table of rows and columns; its first child may be its TableCaption, then TableRow elements of TableHeader and TableCell components. The caption names it, or label where it has none; its rows scroll in it, by the arrow keys too. Leading rows of header cells head the columns; a header cell in another row heads its row. While it has no other row it shows emptyMessage in their place.
args:
  id: Text
  label: Option<Text>
  emptyMessage: Text = "No entries"
  children: html
---
<Table id={id} label={label} emptyMessage={emptyMessage}>{children}</Table>
