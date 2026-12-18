---
summary: Two runs of the echo in one page, each with its status, its Start or Stop and its output, and a read of each, sent to its own run; a form posts to the first, and both reads follow it.
args:
  title: Text = "Pair"
---
<Stack id="pair">
  <Heading id="title">{title}</Heading>
  <Program run="echoRun" as="run" isolationMessage="Not cross-origin isolated: {detail}" startMessage="Not started: {code}: {detail}" loadMessage="Not loaded: {detail}" refusedMessage="Refused {primitive}: {detail}" trapMessage="Stopped: {detail}">
    <Panel id="echo">
      <PanelHeader id="head">
        <SectionHeading id="name" level={2}>Echo</SectionHeading>
        <RunStatus id="status" run={run} />
      </PanelHeader>
      <RunLog id="log" label="Echo output" lines={run.output} dropped={run.dropped} />
    </Panel>
  </Program>
  <Program run="otherRun" as="other" isolationMessage="Not cross-origin isolated: {detail}" startMessage="Not started: {code}: {detail}" loadMessage="Not loaded: {detail}" refusedMessage="Refused {primitive}: {detail}" trapMessage="Stopped: {detail}">
    <Panel id="other">
      <PanelHeader id="head">
        <SectionHeading id="name" level={2}>Other</SectionHeading>
        <RunStatus id="status" run={other} />
      </PanelHeader>
      <ActionRow id="controls">
        <If test={other.phase == Running}>
          <ActionButton id="stop" variant="secondary" onPress={stopOther()}>Stop other</ActionButton>
          <Else>
            <ActionButton id="start" onPress={startOther()}>Start other</ActionButton>
          </Else>
        </If>
      </ActionRow>
      <RunLog id="log" label="Other output" lines={other.output} dropped={other.dropped} />
    </Panel>
  </Program>
  <Query source="items" as="items" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="read-echo">
      <If test={items.phase == Failed}>
        <AccessNotice id="read-error">{items.error}</AccessNotice>
      </If>
      <Paragraph id="posts">echo posts {items.data.posts}</Paragraph>
    </Stack>
  </Query>
  <Query source="otherItems" as="otherItems" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="read-other">
      <If test={otherItems.phase == Failed}>
        <AccessNotice id="read-error">{otherItems.error}</AccessNotice>
      </If>
      <Paragraph id="posts">other posts {otherItems.data.posts}</Paragraph>
    </Stack>
  </Query>
  <Form id="add" label="Add" as="form" onSubmit={addItem(args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer">
    <TextField id="text" name="text" label="Text" required={false}>Text</TextField>
    <SubmitButton id="send">Send</SubmitButton>
  </Form>
</Stack>
