/// Edit a typed view and bind it to a public snapshot.
package app;
use entaxis-ui-jsx, entaxis-ui-kit, entaxis-ui-document;

/// Bind only the fields this page needs. Colors use RGB channels.
fn document() -> entaxis-ui-document::Document {
    let theme = put(kit_theme(), "accent", [13, 77, 145]);
    let views = [decl("component:app/Index"), decl("component:app/Greeting")];
    ui_document("First page", theme, views, "Index", {reader: "world"})
}

/// A project can add a component alongside the ones from the kit.
component Greeting(name: String) {
    <Column id="greeting">
      <Badge id="status" text="FIRST STEPS" />
      <Text id="title" role="heading" variant="kit-heading">Hello, {name}.</Text>
      <Paragraph id="intro" text="This page was built from Entaxis JSX." />
    </Column>
}

/// The landing page uses the kit and a custom greeting.
component Index(reader: String) {
    <Column id="home">
      <Greeting name={reader} />
      <LinkButton id="more" href="#details" text="Read more" />
      <InfoCard id="details" title_id="subject" text_id="description" title="A portable page" text="The same tree is available to other targets." />
    </Column>
}
