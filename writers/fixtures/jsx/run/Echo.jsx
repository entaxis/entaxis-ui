---
summary: A program run in the page, the synthetic echo of the run-host fixtures - its status, its Start or Stop and its output - and a read and a form whose requests the page sends to the program's listener in place of its own origin.
args:
  title: Text
---
<Stack id="echo">
  <Heading id="title">{title}</Heading>
  <Program run="echoRun" as="run" isolationMessage="Not cross-origin isolated: {detail}" startMessage="Not started: {code}: {detail}" loadMessage="Not loaded: {detail}" refusedMessage="Refused {primitive}: {detail}" trapMessage="Stopped: {detail}">
    <Panel id="program">
      <PanelHeader id="head">
        <SectionHeading id="name" level={2}>Echo</SectionHeading>
        <RunStatus id="status" run={run} />
      </PanelHeader>
      <ActionRow id="controls">
        <If test={run.phase == Running}>
          <ActionButton id="stop" variant="secondary" onPress={stopEcho()}>Stop</ActionButton>
          <Else>
            <ActionButton id="start" onPress={startEcho()}>Start</ActionButton>
          </Else>
        </If>
      </ActionRow>
      <If test={run.error != ""}>
        <AccessNotice id="error">{run.error}</AccessNotice>
      </If>
      <RunLog id="log" label="Output" lines={run.output} dropped={run.dropped} />
    </Panel>
  </Program>
  <Query source="items" as="items" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="read">
      <Status id="phase">{items.phase}</Status>
      <If test={items.phase == Failed}>
        <AccessNotice id="read-error">{items.error}</AccessNotice>
      </If>
      <Paragraph id="answer">{items.data.target}</Paragraph>
    </Stack>
  </Query>
  <Form id="add" label="Add" as="form" onSubmit={addItem(args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer">
    <TextField id="text" name="text" label="Text" required={false}>Text</TextField>
    <SubmitButton id="send">Send</SubmitButton>
    <If test={form.phase == Answered}>
      <Paragraph id="answer">{form.answer.target}</Paragraph>
    </If>
    <If test={form.phase == Failed}>
      <AccessNotice id="send-error">{form.error}</AccessNotice>
    </If>
  </Form>
</Stack>
