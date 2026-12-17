---
summary: The trace of a session, its last lines read with query parameters; step 0 repeats per instance, so the lines are keyed by position.
args:
  title: Text
  limit: Natural
---
<Stack id="trace">
  <Heading id="title">{title}</Heading>
  <Paragraph id="note">The last {limit} steps</Paragraph>
  <Query source="traceLines" limit={limit} as="session">
    <Collection id="lines" label="Trace">
      <Each of={session.data} as="line" keyBy="index">
        <Paragraph id="line">Step {line.step}: {line.instance} {line.outcome}</Paragraph>
      </Each>
    </Collection>
  </Query>
</Stack>
