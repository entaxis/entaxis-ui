---
summary: One refused construct.
args:
  x: Text
---
<Stack id="root">
  <If test={!x.done}>
    <Badge id="b">x</Badge>
  </If>
</Stack>
