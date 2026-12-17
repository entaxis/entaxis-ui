---
summary: One refused construct.
args:
  x: Text
---
<Stack id="root">
  <Each of={x.items} as="item" keyBy="index">
    <Badge id="b" key={item}>{item}</Badge>
  </Each>
</Stack>
