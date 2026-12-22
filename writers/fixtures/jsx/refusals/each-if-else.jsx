---
summary: One refused construct.
args:
  x: Text
---
<Stack id="root">
  <Each of={x.items} as="item">
    <If test={item.shown}>
      <Badge id="a" key={item.id}>{item.id}</Badge>
      <Else><Badge id="b">x</Badge></Else>
    </If>
  </Each>
</Stack>
