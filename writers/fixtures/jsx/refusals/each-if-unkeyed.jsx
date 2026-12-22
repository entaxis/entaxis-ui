---
summary: One refused construct.
args:
  x: Text
---
<Stack id="root">
  <Each of={x.items} as="item">
    <If test={item.shown}><Badge id="a">{item.id}</Badge></If>
  </Each>
</Stack>
