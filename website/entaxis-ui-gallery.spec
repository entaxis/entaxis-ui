/// The component library shows and renders the same eight calls.
package entaxis-ui-gallery;
use entaxis-ui-kit, entaxis-ui-jsx;

/// All IDs are local to this page. Each example is an ordinary use of the kit.
component Gallery() {
    <Column id="specimens" variant="showroom">
      <LinkButton id="begin" href="guide.html" text="Start building" />
      <Badge id="ready" text="Published" />
      <InfoCard id="lesson" title_id="topic" text_id="description" title="Reading a view" text="Follow the same page tree from JSX to HTML." />
      <TextLink id="docs" href="guide.html" text="Read the guide" />
      <Heading id="headline" text="First steps" />
      <Subheading id="section" text="Your project" />
      <Paragraph id="body-copy" text="A view receives the public fields it needs." />
      <Code id="command" filename="Terminal" language="Shell" source="entaxis-ui test hello" />
    </Column>
}
