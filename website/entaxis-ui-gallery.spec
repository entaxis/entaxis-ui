/// The component library shows and renders the same calls.
package entaxis-ui-gallery;
use entaxis-ui-kit, entaxis-ui-jsx;

/// All IDs are local to this page. Each example is an ordinary use of the kit.
component Gallery() {
    <Column id="specimens" variant="showroom">
      <Tabs id="notebook" label="Notes">
        <Tab id="draft" label="Draft">
          <Paragraph id="plan">Review the first lesson.</Paragraph>
        </Tab>
        <Tab id="published" label="Published">
          <Badge id="version">Version 1</Badge>
        </Tab>
      </Tabs>
      <Form id="profile" label="Profile">
        <TextField id="name" label="Display name">Use your public name.</TextField>
        <Checkbox id="news">Email updates</Checkbox>
        <Inline id="actions">
          <SubmitButton id="save">Save</SubmitButton>
          <ActionButton id="cancel">Cancel</ActionButton>
        </Inline>
        <AccessNotice id="state">Preview only. Connect a host to edit.</AccessNotice>
      </Form>
      <Choice id="genre" label="Genre">
        <Option id="fiction">Fiction</Option>
        <Option id="history">History</Option>
      </Choice>
      <Collection id="reading-list" label="Reading list">
        <Card id="machine">
          <Paragraph id="machine-title">The Time Machine</Paragraph>
          <Badge id="machine-status">On loan</Badge>
        </Card>
        <Card id="garden">
          <Paragraph id="garden-title">The Secret Garden</Paragraph>
          <Badge id="garden-status">Available</Badge>
        </Card>
      </Collection>
      <Dialog id="loan" label="Loan details">
        <Card id="due">
          <Badge id="due-date">Due Friday</Badge>
          <Paragraph id="reminder">Return The Time Machine to the front desk.</Paragraph>
        </Card>
      </Dialog>
      <Access id="editor" allowed={false} denied="Sign in to edit.">
        <ActionButton id="edit">Edit profile</ActionButton>
      </Access>
      <TextField id="handle" label="Handle">Use 2 to 32 characters.</TextField>
      <Checkbox id="updates">Send weekly updates</Checkbox>
      <SubmitButton id="submit">Save changes</SubmitButton>
      <ActionButton id="refresh">Refresh</ActionButton>
      <AccessNotice id="status">You have read access.</AccessNotice>
      <Card id="course">
        <Badge id="level">Beginner</Badge>
        <Subheading id="course-name">Web basics</Subheading>
        <TextLink id="open" href="index.html">Course home</TextLink>
      </Card>
      <Stack id="list">
        <Paragraph id="first">Create a project.</Paragraph>
        <Paragraph id="second">Build the page.</Paragraph>
      </Stack>
      <Inline id="topics">
        <Badge id="web">Web</Badge>
        <Badge id="native">Native</Badge>
      </Inline>
      <Tiles id="chapters">
        <Card id="left">
          <Paragraph id="intro">1. Getting started</Paragraph>
        </Card>
        <Card id="right">
          <Paragraph id="next">2. Your first page</Paragraph>
        </Card>
      </Tiles>
      <LinkButton id="begin" href="index.html">Go home</LinkButton>
      <Badge id="ready">Published</Badge>
      <InfoCard id="lesson" title_id="topic" text_id="description" title="Reading a view">Follow the same page tree from JSX to HTML.</InfoCard>
      <TextLink id="docs" href="index.html">Back to overview</TextLink>
      <Heading id="headline">First steps</Heading>
      <Subheading id="section">Your project</Subheading>
      <Paragraph id="body-copy">A view receives the public fields it needs.</Paragraph>
      <Code id="command" filename="Terminal" language="Shell">entaxis-ui test hello</Code>
    </Column>
}
