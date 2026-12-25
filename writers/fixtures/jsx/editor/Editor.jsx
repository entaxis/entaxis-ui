---
summary: A source, its caption and its notes, saved together by a form to _/editor/source, beside a code view of the source, all from the check read from _/editor/check in the shapes studio answers - the source's path, text and lines of runs with spec's highlight classes, and spec's diagnostics with their places - which the source's editor and the view draw where they name the source's file; the notes' markers are of ui::Marker. The source's editor and the caption take their first text from the data and the verdict its first option, and each keeps what the person did. A button beside the form holds the source or lets it go, and shows which. A second form finds a word in the source and sends itself as the person changes it - the part it looks in is a list that opens, whose parts come from the data. Tab indents in the source and moves on from the notes.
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
      <Column id="form" role="group" control="Form" variant="kit-form" label="Source and notes" as="form" onSubmit={saveSource(args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer; the outcome is unknown" unknownMessage="It is not known whether the request took effect; check the state before you send it again" repeatedMessage="The request from before was answered">
        <TextField id="caption" name="caption" label="Caption" required={false} initial={check.data.caption}>A line that names the unit.</TextField>
        <CodeEditor id="source" name="source" label="Source" initial={check.data.source.text} lines={check.data.source.lines} file={check.data.source.path} markers={check.data.diagnostics} tabIndents={true}>The unit to check. Tab indents; press Escape, then Tab, to move on.</CodeEditor>
        <CodeEditor id="notes" name="notes" label="Notes" markers={check.data.notes} tabIndents={false}>Notes on the unit, checked for their wording.</CodeEditor>
        <TextField id="remark" name="remark" label="Remark" required={false} rows={3}>What to look at, in as many lines as it takes.</TextField>
        <Choice id="verdict" name="verdict" label="Verdict" initial={check.data.verdict}>
          <Option id="passes" value="passes">Passes</Option>
          <Option id="back" value="back">Goes back</Option>
        </Choice>
        <SubmitButton id="save">Save and check</SubmitButton>
        <Stack id="answer">
          <If test={form.phase == Failed}>
            <If test={form.note != ""}>
              <AccessNotice id="unknown">{form.note} ({form.error})</AccessNotice>
              <Else>
                <AccessNotice id="failed">Could not save: {form.error}</AccessNotice>
              </Else>
            </If>
          </If>
        </Stack>
      </Column>
      <Column id="find" role="group" control="Form" variant="kit-form" label="Find" as="find" onChange={findWord(args: find.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer; the outcome is unknown" unknownMessage="It is not known whether the request took effect; check the state before you send it again" repeatedMessage="The request from before was answered">
        <TextField id="word" name="word" label="Word" required={false}>The word to find; the answer follows as you type.</TextField>
        <Choice id="part" name="part" label="Look in" rows={1} initial={check.data.part}>
          <Option id="all" value="all">The whole source</Option>
          <Each of={check.data.parts} as="part">
            <Option key={part.name} id="part" value={part.name}>{part.title}</Option>
          </Each>
        </Choice>
        <OptionalField id="most" name="most" label="Only the first lines">
          <NaturalField id="count" name="value" label="How many">A number of lines.</NaturalField>
        </OptionalField>
        <Stack id="found">
          <If test={find.phase == Failed}>
            <AccessNotice id="failed">Could not find: {find.error} {find.note}</AccessNotice>
          </If>
          <If test={find.phase == Answered}>
            <Paragraph id="lines">{find.answer.lines} lines hold {find.answer.word}</Paragraph>
          </If>
        </Stack>
      </Column>
      <ActionButton id="hold" pressed={check.data.held} onPress={holdSource()}>Hold</ActionButton>
      <CopyButton id="path" value={check.data.source.path} label="Copy the path of the source">Copy the path</CopyButton>
      <CodeView id="view" label="Checked source" lines={check.data.source.lines} file={check.data.source.path} markers={check.data.diagnostics}>The source as the last check read it.</CodeView>
    </Stack>
  </Query>
</Stack>
