---
summary: One refused construct.
args:
  x: Text
---
<Stack id="root">
  <Each of={sorted(x)} as="item">
    <Badge id="b" key={item}>{item}</Badge>
  </Each>
</Stack>
