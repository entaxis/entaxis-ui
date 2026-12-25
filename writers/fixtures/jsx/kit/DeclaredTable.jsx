---
summary: The values a system declares, as a table - each what the page calls it, its value with its unit, and the key of the source it cites, empty where it cites none. The page chooses the values and their order in the argument that gives the system.
args:
  id: Text
  label: Option<Text>
  parameters: List<ui::DeclaredParameter>
  nameHeading: Text = "Name"
  valueHeading: Text = "Value"
  sourceHeading: Text = "Source"
  emptyMessage: Text = "No values"
---
<Table id={id} label={label} emptyMessage={emptyMessage}>
  <TableRow id="head">
    <TableHeader id="name">{nameHeading}</TableHeader>
    <TableHeader id="value">{valueHeading}</TableHeader>
    <TableHeader id="source">{sourceHeading}</TableHeader>
  </TableRow>
  <Each of={parameters} as="p">
    <TableRow id="parameter" key={p.name}>
      <TableHeader id="name">{p.label}</TableHeader>
      <TableCell id="value">{p.value.text}</TableCell>
      <TableCell id="source">{p.source}</TableCell>
    </TableRow>
  </Each>
</Table>
