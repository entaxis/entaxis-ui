---
summary: A cir/1 program run in the page by cir's interpreter - its status, its Stop and its output - and a read and a form whose requests the page sends to it.
args:
  title: Text = "Mirror"
---
<Stack id="mirror">
  <Heading id="title">{title}</Heading>
  <Program run="mirrorRun" as="run" isolationMessage="Not cross-origin isolated: {detail}" startMessage="Not started: {code}: {detail}" loadMessage="Not loaded: {detail}" refusedMessage="Refused {primitive}: {detail}" trapMessage="Stopped: {detail}">
    <Panel id="program">
      <PanelHeader id="head">
        <SectionHeading id="name" level={2}>Mirror</SectionHeading>
        <RunStatus id="status" run={run} />
      </PanelHeader>
      <ActionRow id="controls">
        <ActionButton id="stop" variant="secondary" onPress={stopMirror()}>Stop</ActionButton>
      </ActionRow>
      <If test={run.error != ""}>
        <AccessNotice id="error">{run.error}</AccessNotice>
      </If>
      <RunLog id="log" label="Output" lines={run.output} dropped={run.dropped} />
    </Panel>
  </Program>
  <Actor id="actor" name="Requests" />
</Stack>
