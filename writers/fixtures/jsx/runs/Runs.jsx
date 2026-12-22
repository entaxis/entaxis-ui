---
summary: The scenarios of a model as rows, each with a button that runs it, which stands in no form, and its status as a badge; and rows that end in a badge of each tone or in a plain value.
args:
  runLabel: Text = "Run {name}"
---
<Stack id="runs">
  <Heading id="title">Runs</Heading>
  <FieldTable id="tones" label="Tones">
    <Inline id="ok">
      <Label id="name">Passed</Label>
      <Badge id="value" tone="ok">ok</Badge>
    </Inline>
    <Inline id="info">
      <Label id="name">Running</Label>
      <Badge id="value" tone="info">info</Badge>
    </Inline>
    <Inline id="warn">
      <Label id="name">Slow</Label>
      <Badge id="value" tone="warn">warn</Badge>
    </Inline>
    <Inline id="error">
      <Label id="name">Failed</Label>
      <Badge id="value" tone="error">error</Badge>
    </Inline>
    <Inline id="neutral">
      <Label id="name">Unknown</Label>
      <Badge id="value">neutral</Badge>
    </Inline>
    <Inline id="plain">
      <Label id="name">Plain</Label>
      <Paragraph id="value">a value</Paragraph>
    </Inline>
  </FieldTable>
  <Query source="runList" as="list">
    <FieldTable id="list" label="Scenarios">
      <Each of={list.data} as="scenario">
        <Inline id="scenario" key={scenario.name}>
          <Label id="name">{scenario.name}</Label>
          <RunButton id="run" scenario={scenario.name} label={runLabel(name: scenario.name)}>Run</RunButton>
          <Badge id="status" tone={scenario.status} tones="passed=ok, failed=error, *=neutral">{scenario.status}</Badge>
        </Inline>
      </Each>
    </FieldTable>
  </Query>
</Stack>
