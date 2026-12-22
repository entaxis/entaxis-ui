---
summary: A run of the echo on a grant that lacks the environment name it requires, whose start the host refuses; its status and the start message show why.
args:
  title: Text = "Narrow"
---
<Stack id="narrow">
  <Heading id="title">{title}</Heading>
  <Program run="narrowRun" as="run" isolationMessage="Not cross-origin isolated: {detail}" startMessage="Not started: {code}: {detail}" loadMessage="Not loaded: {detail}" refusedMessage="Refused {primitive}: {detail}" trapMessage="Stopped: {detail}">
    <Panel id="program">
      <PanelHeader id="head">
        <SectionHeading id="name" level={2}>Narrow</SectionHeading>
        <RunStatus id="status" run={run} />
      </PanelHeader>
      <If test={run.error != ""}>
        <AccessNotice id="error">{run.error}</AccessNotice>
      </If>
      <RunLog id="log" label="Output" lines={run.output} dropped={run.dropped} />
    </Panel>
  </Program>
</Stack>
