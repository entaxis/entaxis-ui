---
summary: A workbench of a model as entaxis-studio shows one, with the number of its types known when the page is built, its diagnostics as chips that count them, and the number of its scenarios.
args:
  service: ui::Service
---
<Stack id="workbench">
  <Heading id="title">Workbench</Heading>
  <Paragraph id="types">{count(service.types)} types</Paragraph>
  <Query source="workbenchDiagnostics" as="report">
    <ChipRow id="summary" label="Diagnostics">
      <Badge id="errors">{count(report.data.errors)} errors</Badge>
      <Badge id="warnings">{count(report.data.warnings)} warnings</Badge>
      <Badge id="obligations">{count(report.data.obligations)} obligations</Badge>
    </ChipRow>
  </Query>
  <Query source="workbenchScenarios" as="scenarios">
    <Paragraph id="scenarios">{count(scenarios.data)} scenarios</Paragraph>
  </Query>
</Stack>
