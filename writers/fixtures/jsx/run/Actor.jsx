---
summary: One actor of a page that shares a program run with another, its name, the run's answer to a read with the POSTs it took, and a form that posts to it; both requests go to the run's listener.
args:
  id: Text
  name: Text
---
<Stack id={id}>
  <SectionHeading id="name" level={2}>{name}</SectionHeading>
  <Query source="items" as="items" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="read">
      <Status id="phase">{items.phase}</Status>
      <If test={items.phase == Failed}>
        <AccessNotice id="read-error">{items.error}</AccessNotice>
      </If>
      <Paragraph id="posts">posts {items.data.posts}</Paragraph>
    </Stack>
  </Query>
  <Form id="add" label="Add" as="form" onSubmit={addItem(args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer">
    <TextField id="text" name="text" label="Text" required={false}>Text</TextField>
    <SubmitButton id="send">Send</SubmitButton>
    <If test={form.phase == Failed}>
      <AccessNotice id="send-error">{form.error}</AccessNotice>
    </If>
  </Form>
</Stack>
