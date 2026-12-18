---
summary: A source and its notes, each in a code editor whose markers come from a check read from _/editor/check - the source's of ui::Marker, the notes' of findings of the same fields - and saved together by a form to _/editor/source; Tab indents in the source and moves on from the notes.
args:
  title: Text
---
<Stack id="editor">
  <Heading id="title">{title}</Heading>
  <Query source="editorCheck" as="check" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="live">
      <If test={check.phase == Failed}>
        <AccessNotice id="check-error">Could not read the check: {check.error}</AccessNotice>
      </If>
      <Column id="form" role="group" control="Form" variant="kit-form" label="Source and notes" as="form" onSubmit={saveSource(args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer; the outcome is unknown">
        <CodeEditor id="source" name="source" label="Source" markers={check.data.markers} tabIndents={true}>The unit to check. Tab indents; press Escape, then Tab, to move on.</CodeEditor>
        <CodeEditor id="notes" name="notes" label="Notes" markers={check.data.findings} tabIndents={false}>Notes on the unit, checked for their wording.</CodeEditor>
        <SubmitButton id="save">Save and check</SubmitButton>
        <Stack id="answer">
          <If test={form.phase == Failed}>
            <AccessNotice id="failed">Could not save: {form.error}</AccessNotice>
          </If>
        </Stack>
      </Column>
    </Stack>
  </Query>
</Stack>
