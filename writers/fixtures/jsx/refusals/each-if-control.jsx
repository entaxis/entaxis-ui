---
summary: One refused construct.
args:
  x: Text
---
<Stack id="root">
  <Each of={x.items} as="item">
    <If test={item.shown}>
      <If test={item.ready}><Badge id="a" key={item.id}>{item.id}</Badge></If>
    </If>
  </Each>
</Stack>
