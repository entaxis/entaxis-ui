---
summary: A badge while the kind its caller passes is a closed set.
args:
  kind: ui::ValueKind
---
<Stack id="kind">
  <If test={kind == Member}>
    <Badge id="closed">closed set</Badge>
  </If>
</Stack>
