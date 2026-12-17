---
summary: One refused construct.
args:
  x: Text
---
<Stack id="root">
  <Each of={x.items} as="item">
    <Badge id="a" key={item}>{item}</Badge>
    <Badge id="b" key={item}>{item}</Badge>
  </Each>
</Stack>
