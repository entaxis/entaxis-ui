---
summary: The quantities a level rolls up over its parts, as a table - each with its value here, the budget of the level above, and whether it stays within it, as a badge.
args:
  id: Text
  label: Option<Text>
  quantities: List<ui::RolledUp>
  quantityHeading: Text = "Quantity"
  valueHeading: Text = "Here"
  budgetHeading: Text = "Budget above"
  withinHeading: Text = "Held"
  withinLabel: Text = "within"
  overLabel: Text = "over"
  emptyMessage: Text = "Nothing is rolled up"
---
<Table id={id} label={label} emptyMessage={emptyMessage}>
  <TableRow id="head">
    <TableHeader id="quantity">{quantityHeading}</TableHeader>
    <TableHeader id="value">{valueHeading}</TableHeader>
    <TableHeader id="budget">{budgetHeading}</TableHeader>
    <TableHeader id="within">{withinHeading}</TableHeader>
  </TableRow>
  <Each of={quantities} as="q">
    <TableRow id="quantity" key={q.quantity}>
      <TableHeader id="name">{q.quantity}</TableHeader>
      <TableCell id="value">{q.value.text}</TableCell>
      <TableCell id="budget">{q.budget.text}</TableCell>
      <TableCell id="within">
        <If test={q.within}>
          <Badge id="held" tone="ok">{withinLabel}</Badge>
          <Else>
            <Badge id="over" tone="error">{overLabel}</Badge>
          </Else>
        </If>
      </TableCell>
    </TableRow>
  </Each>
</Table>
