---
summary: A workbench of a model as entaxis-studio shows one, with the number of its types known when the page is built, its diagnostics as chips that count them and take a tone when a count is not zero, beside a chip of the share of its obligations decided, toned by a comparison with a decimal, Undo and Redo as secondary buttons of forms that reload them, a seed of the simulation as a whole number of spec-model/2 that a form sends exactly and shows as the service answers it, the events of a list without a lifecycle as disclosures available without a note, one given available false and one given none, beside a row whose notes alone say which is available, Publish available while the model has no errors and Export always, and its scenarios as a table whose rows hold a chip of the status, a chip of the time its last run took, toned by a comparison with a duration, and a quiet Run button, whose form and button the message runLabel names by the row's scenario while the button shows Run; and a plan of spec-model/2, a priority, a list of levels and a map of rates keyed by priority, each a Choice that names its closed set, so the service takes each member whole; and a generic fire form whose parameters arrive in the data, each a Choice whose closed set is the parameter's enum, named by the data.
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
  <ActionRow id="events">
    <Disclosure id="add" label="add" available={true}>
      <Paragraph id="body">Adds an item to the list.</Paragraph>
    </Disclosure>
    <Disclosure id="clear" label="clear" available={true}>
      <Paragraph id="body">Clears the list.</Paragraph>
    </Disclosure>
    <Disclosure id="archive" label="archive" available={false}>
      <Paragraph id="body">Archives the list.</Paragraph>
    </Disclosure>
    <Disclosure id="purge" label="purge">
      <Paragraph id="body">Purges the list.</Paragraph>
    </Disclosure>
  </ActionRow>
  <ActionRow id="noted">
    <Disclosure id="open" label="open">
      <Available id="note">Available in Draft</Available>
    </Disclosure>
    <Disclosure id="close" label="close">
      <Unavailable id="note">No transition on close from Draft</Unavailable>
    </Disclosure>
  </ActionRow>
  <Query source="workbenchDiagnostics" as="report">
    <ChipRow id="summary" label="Diagnostics">
      <Badge id="errors" tone={count(report.data.errors) > 0} tones="true=error, false=ok, *=neutral">{count(report.data.errors)} errors</Badge>
      <Badge id="warnings" tone={count(report.data.warnings) > 0} tones="true=warn, false=ok, *=neutral">{count(report.data.warnings)} warnings</Badge>
      <Badge id="obligations" tone={count(report.data.obligations) >= 1} tones="true=warn, false=ok, *=neutral">{count(report.data.obligations)} obligations</Badge>
      <Badge id="decided" tone={report.data.decided >= 0.75} tones="true=ok, false=warn, *=neutral">{report.data.decided} decided</Badge>
    </ChipRow>
  </Query>
  <Query source="workbenchDiagnostics" as="health">
    <ActionRow id="release">
      <Disclosure id="publish" label="Publish" available={count(health.data.errors) == 0}>
        <Paragraph id="body">Publishes the model, which has no errors.</Paragraph>
      </Disclosure>
      <Disclosure id="export" label="Export" available={true}>
        <Paragraph id="body">Exports the model as it is.</Paragraph>
      </Disclosure>
    </ActionRow>
  </Query>
  <Query source="workbenchScenarios" as="scenarios">
    <DataTable id="scenarios">
      <TableCaption id="caption">{count(scenarios.data)} scenarios</TableCaption>
      <TableRow id="head">
        <TableHeader id="name">Scenario</TableHeader>
        <TableHeader id="status">Status</TableHeader>
        <TableHeader id="steps">Steps</TableHeader>
        <TableHeader id="took">Time</TableHeader>
        <TableHeader id="run">Run</TableHeader>
      </TableRow>
      <Each of={scenarios.data} as="scenario">
        <TableRow id="scenario" key={scenario.name}>
          <TableCell id="name">{scenario.name}</TableCell>
          <TableCell id="status">
            <Badge id="chip" tone={scenario.status} tones="passed=ok, failed=error, *=neutral">{scenario.status}</Badge>
          </TableCell>
          <TableCell id="steps">{scenario.steps}</TableCell>
          <TableCell id="took">
            <Badge id="chip" tone={scenario.took > 1.5s} tones="true=warn, false=ok, *=neutral">{scenario.took}</Badge>
          </TableCell>
          <TableCell id="run">
            <Form id="run" label={runLabel(name: scenario.name)} as="run" onSubmit={workbenchRun(scenario: scenario.name)}>
              <SubmitButton id="go" variant="quiet" label={runLabel(name: scenario.name)}>Run</SubmitButton>
            </Form>
          </TableCell>
        </TableRow>
      </Each>
    </DataTable>
  </Query>
  <Form id="plan" label="Plan" as="plan" onSubmit={workbenchPlan(args: plan.draft)}>
    <Choice id="priority" name="priority" label="Priority" closedSet="WorkbenchPriority">
      <Option id="low" value="Low">Low</Option>
      <Option id="high" value="High">High</Option>
    </Choice>
    <ListField id="levels" name="levels" label="Levels">
      <Choice id="level" name="item" label="Level" closedSet="WorkbenchPriority">
        <Option id="low" value="Low">Low</Option>
        <Option id="high" value="High">High</Option>
      </Choice>
    </ListField>
    <MapField id="rates" name="rates" label="Rates">
      <Choice id="key" name="key" label="Priority of the rate" closedSet="WorkbenchPriority">
        <Option id="low" value="Low">Low</Option>
        <Option id="high" value="High">High</Option>
      </Choice>
      <NaturalField id="value" name="value" label="Rate">A natural number</NaturalField>
    </MapField>
    <SubmitButton id="go" variant="secondary">Plan</SubmitButton>
    <Paragraph id="planned">{plan.answer.priority}</Paragraph>
    <Paragraph id="failed">{plan.error}</Paragraph>
  </Form>
  <Query source="workbenchParams" as="params">
    <Form id="fire" label="Fire" as="fire" onSubmit={workbenchFire(args: fire.draft)}>
      <Each of={params.data} as="param">
        <Choice id="param" key={param.name} name={param.name} label={param.name} closedSet={param.typeName}>
          <Each of={param.members} as="member">
            <Option id="option" key={member} value={member}>{member}</Option>
          </Each>
        </Choice>
      </Each>
      <SubmitButton id="go" variant="secondary">Fire</SubmitButton>
      <Paragraph id="fired">{fire.answer.inputs}</Paragraph>
      <Paragraph id="failed">{fire.error}</Paragraph>
    </Form>
  </Query>
</Stack>
