---
summary: A workbench of a model as entaxis-studio shows one, with the number of its types known when the page is built, its diagnostics as chips that count them and take a tone when a count is not zero, and the number of its scenarios, with Undo and Redo as secondary buttons of forms that reload them.
args:
  service: ui::Service
---
<Stack id="workbench">
  <Heading id="title">Workbench</Heading>
  <Toolbar id="model">
    <Badge id="types" tone={count(service.types) > 0} tones="true=info, false=warn, *=neutral">{count(service.types)} types</Badge>
    <ActionRow id="history">
      <Form id="undo" label="Undo" as="undo" onSubmit={workbenchUndo()}>
        <SubmitButton id="go" variant="secondary">Undo</SubmitButton>
      </Form>
      <Form id="redo" label="Redo" as="redo" onSubmit={workbenchRedo()}>
        <SubmitButton id="go" variant="secondary">Redo</SubmitButton>
      </Form>
    </ActionRow>
  </Toolbar>
  <Query source="workbenchDiagnostics" as="report">
    <ChipRow id="summary" label="Diagnostics">
      <Badge id="errors" tone={count(report.data.errors) > 0} tones="true=error, false=ok, *=neutral">{count(report.data.errors)} errors</Badge>
      <Badge id="warnings" tone={count(report.data.warnings) > 0} tones="true=warn, false=ok, *=neutral">{count(report.data.warnings)} warnings</Badge>
      <Badge id="obligations" tone={count(report.data.obligations) >= 1} tones="true=warn, false=ok, *=neutral">{count(report.data.obligations)} obligations</Badge>
    </ChipRow>
  </Query>
  <Query source="workbenchScenarios" as="scenarios">
    <Paragraph id="scenarios">{count(scenarios.data)} scenarios</Paragraph>
  </Query>
</Stack>
