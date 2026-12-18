---
summary: A workbench of a model as entaxis-studio shows one, with the number of its types known when the page is built, its diagnostics as chips that count them and take a tone when a count is not zero, Undo and Redo as secondary buttons of forms that reload them, a seed of the simulation as a whole number of spec-model/2 that a form sends exactly and shows as the service answers it, and its scenarios as a table whose rows hold a chip of the status and a quiet Run button, whose form and button the message runLabel names by the row's scenario while the button shows Run.
args:
  service: ui::Service
  runLabel: Text = "Run {name}"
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
    <Form id="seed" label="Seed" as="seed" onSubmit={workbenchSeed(args: seed.draft)}>
      <IntegerField id="value" name="seed" label="Seed">A whole number, such as -12</IntegerField>
      <SubmitButton id="go" variant="secondary">Set seed</SubmitButton>
      <Paragraph id="set">{seed.answer.seed}</Paragraph>
    </Form>
  </Toolbar>
  <Query source="workbenchDiagnostics" as="report">
    <ChipRow id="summary" label="Diagnostics">
      <Badge id="errors" tone={count(report.data.errors) > 0} tones="true=error, false=ok, *=neutral">{count(report.data.errors)} errors</Badge>
      <Badge id="warnings" tone={count(report.data.warnings) > 0} tones="true=warn, false=ok, *=neutral">{count(report.data.warnings)} warnings</Badge>
      <Badge id="obligations" tone={count(report.data.obligations) >= 1} tones="true=warn, false=ok, *=neutral">{count(report.data.obligations)} obligations</Badge>
    </ChipRow>
  </Query>
  <Query source="workbenchScenarios" as="scenarios">
    <DataTable id="scenarios">
      <TableCaption id="caption">{count(scenarios.data)} scenarios</TableCaption>
      <TableRow id="head">
        <TableHeader id="name">Scenario</TableHeader>
        <TableHeader id="status">Status</TableHeader>
        <TableHeader id="steps">Steps</TableHeader>
        <TableHeader id="run">Run</TableHeader>
      </TableRow>
      <Each of={scenarios.data} as="scenario">
        <TableRow id="scenario" key={scenario.name}>
          <TableCell id="name">{scenario.name}</TableCell>
          <TableCell id="status">
            <Badge id="chip" tone={scenario.status} tones="passed=ok, failed=error, *=neutral">{scenario.status}</Badge>
          </TableCell>
          <TableCell id="steps">{scenario.steps}</TableCell>
          <TableCell id="run">
            <Form id="run" label={runLabel(name: scenario.name)} as="run" onSubmit={workbenchRun(scenario: scenario.name)}>
              <SubmitButton id="go" variant="quiet" label={runLabel(name: scenario.name)}>Run</SubmitButton>
            </Form>
          </TableCell>
        </TableRow>
      </Each>
    </DataTable>
  </Query>
</Stack>
