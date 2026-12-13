/// The component library shows and renders the same eight calls.
package entaxis-ui-gallery;
use entaxis-ui-kit, entaxis-ui-jsx;

/// All IDs are local to this page. Each example is an ordinary use of the kit.
component Gallery() {
    <Column id="specimens" variant="showroom">
      <LinkButton id="begin" href="guide.html">Start building</LinkButton>
      <Badge id="ready">Published</Badge>
      <InfoCard id="lesson" title_id="topic" text_id="description" title="Reading a view">Follow the same page tree from JSX to HTML.</InfoCard>
      <TextLink id="docs" href="guide.html">Read the guide</TextLink>
      <Heading id="headline">First steps</Heading>
      <Subheading id="section">Your project</Subheading>
      <Paragraph id="body-copy">A view receives the public fields it needs.</Paragraph>
      <Code id="command" filename="Terminal" language="Shell">entaxis-ui test hello</Code>
    </Column>
}
