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
