---
summary: A hint while the input its caller passes takes a natural number.
args:
  input: ui::ServiceInput
---
<Stack id="hint">
  <If test={input.kind == Natural}>
    <Paragraph id="natural">Digits only</Paragraph>
  </If>
</Stack>
