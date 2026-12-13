/// Alternative starter projects shown beside the unmodified hello example.
package entaxis-ui-samples;
use entaxis-ui-jsx, entaxis-ui-kit;

/// Stack two kit components and a local link.
component Reading() {
    <Column id="reading">
      <Badge id="tag">New lesson</Badge>
      <Heading id="title">Reading list</Heading>
      <InfoCard id="lesson" title_id="topic" text_id="note" title="Components">Build a page out of smaller views.</InfoCard>
      <TextLink id="again" href="#title">Back to the title</TextLink>
    </Column>
}

/// Display a command inside a labeled code block.
component Command() {
    <Column id="example">
      <Heading id="title">Test your page</Heading>
      <Code id="command" filename="Terminal" language="Shell">entaxis-ui test hello</Code>
      <Paragraph id="hint">The command runs the publication scenario.</Paragraph>
    </Column>
}

/// Native keyboard navigation with two panels.
component Panels() {
    <Stack id="reader">
      <Heading id="title">Field notes</Heading>
      <Tabs id="notes" label="Notebook">
        <Tab id="drafts" label="Drafts">
          <Paragraph id="next">Finish the map.</Paragraph>
        </Tab>
        <Tab id="published" label="Published">
          <Card id="story">
            <Badge id="tag">New</Badge>
            <Subheading id="trip">At the lake</Subheading>
          </Card>
        </Tab>
      </Tabs>
    </Stack>
}

/// Change the public decision to see the other branch. A real host enables editing.
component Profile() {
    <Stack id="page">
      <Heading id="title">Your profile</Heading>
      <Access id="editor" allowed={true} denied="Sign in to edit.">
        <Form id="profile" label="Profile">
          <TextField id="name" label="Display name">Use a public name.</TextField>
          <Checkbox id="news">Email updates</Checkbox>
          <Inline id="actions">
            <SubmitButton id="save">Save</SubmitButton>
            <ActionButton id="reset">Reset</ActionButton>
          </Inline>
          <AccessNotice id="status">Preview only. Connect a host to edit.</AccessNotice>
        </Form>
      </Access>
    </Stack>
}
