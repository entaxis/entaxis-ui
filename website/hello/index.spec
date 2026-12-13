/// A first page.
package app;
use entaxis-ui-kit;

/// Greet this reader.
component Welcome(name: String) {
    <Heading id="title">Hello, {name}.</Heading>
}

/// The page starts here.
component Index() {
    <Welcome name="world" />
}
