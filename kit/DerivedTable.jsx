---
summary: The quantities of the level above that a level derives again from its own parts, as a table - each with the value it derives, the value declared above, and the difference between them as a badge, toned by whether it stays within the bound of the level. Where the declared value is 0 the difference has no share, and noShareLabel stands there.
args:
  id: Text
  label: Option<Text>
  quantities: List<ui::Abstracted>
  quantityHeading: Text = "Quantity above"
  derivedHeading: Text = "Derived"
  declaredHeading: Text = "Declared"
  errorHeading: Text = "Difference"
  noShareLabel: Text = "no share"
  emptyMessage: Text = "Nothing is derived again"
---
<Table id={id} label={label} emptyMessage={emptyMessage}>
  <TableRow id="head">
    <TableHeader id="quantity">{quantityHeading}</TableHeader>
    <TableHeader id="derived">{derivedHeading}</TableHeader>
    <TableHeader id="declared">{declaredHeading}</TableHeader>
    <TableHeader id="error">{errorHeading}</TableHeader>
  </TableRow>
  <Each of={quantities} as="q">
    <TableRow id="quantity" key={q.quantity}>
      <TableHeader id="name">{q.quantity}</TableHeader>
      <TableCell id="derived">{q.derived.text}</TableCell>
      <TableCell id="declared">{q.declared.text}</TableCell>
      <TableCell id="error">
        <If test={present(q.error)}>
          <Badge id="share" tone={q.within} tones="true=ok, *=error">{q.error.text}</Badge>
          <Else>
            <Badge id="none" tone={q.within} tones="true=ok, *=error">{noShareLabel}</Badge>
          </Else>
        </If>
      </TableCell>
    </TableRow>
  </Each>
</Table>
