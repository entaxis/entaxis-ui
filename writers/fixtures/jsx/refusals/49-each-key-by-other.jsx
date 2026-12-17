---
summary: One refused construct.
args:
  x: Text
---
<Stack id="root">
  <Each of={x.items} as="item" keyBy="name">
    <Badge id="b">{item}</Badge>
  </Each>
</Stack>
