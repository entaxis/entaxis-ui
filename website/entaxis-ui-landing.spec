/// The Entaxis UI site, authored as portable views.
package entaxis-ui-landing;
use entaxis-ui-jsx, entaxis-ui-kit, entaxis-ui-gallery;

/// Keep terminal commands as raw, selectable text with real line breaks.
struct Listings {
    build: String,
    verify: String,
    derive: String,
    grid: String,
}

/// Examples for a fresh project or a checkout of this website.
fn guide_listings() -> Listings {
    {
        build: "entaxis-ui init hello\nentaxis-ui build hello",
        verify: "entaxis-ui test hello\nentaxis-ui tree hello",
        derive: "entaxis-ui derive examples/form\nentaxis-ui random-walk examples/form --walks \
            100",
        grid: "entaxis-ui optimize --param min_card=320\nentaxis-ui hill-climb --param \
            min_card=320",
    }
}

/// The shell is shared by the homepage, component library, authoring guide and source viewer.
component Site(home: Bool, guide: Bool, library: Bool, listings: Listings) {
    <Column id="document" role="document">
      <Link id="skip" href="#content" variant="skip">Skip to content</Link>
      <Row id="top" role="header" variant="wrap bar">
        <Link id="brand" href="index.html" variant="brand">Entaxis UI</Link>
        <Row id="menu" role="navigation" variant="nav" label="Site">
          <Link id="overview" href="index.html">Overview</Link>
          <If test={home}>
            <Link id="demo" href="#examples">Playground</Link>
          </If>
          <Link id="browse" href="components.html">Components</Link>
          <Link id="read" href="guide.html">Guide</Link>
          <Link id="source" href="source.html" variant="source">View source</Link>
        </Row>
      </Row>
      <Column id="content" role="main">
        <If test={home}>
          <Overview />
          <Else>
            <If test={guide}>
              <Guide listings={listings} />
              <Else>
                <If test={library}>
                  <Library />
                  <Else>
                    <SourcePage />
                  </Else>
                </If>
              </Else>
            </If>
          </Else>
        </If>
      </Column>
      <Row id="bottom" role="footer" variant="wrap foot">
        <Link id="top-link" href="#top" variant="brand">Entaxis UI</Link>
        <Text id="build-note">Built with Entaxis UI</Text>
        <Link id="guide-link" href="guide.html">Authoring guide</Link>
      </Row>
    </Column>
}

/// The overview, interactive examples and two output formats.
component Overview() {
    <Column id="home">
      <Row id="hero" variant="wrap hero">
        <Column id="pitch">
          <Text id="label" variant="eyebrow">ENTAXIS UI</Text>
          <Text id="headline" role="heading">One view. Web and native.</Text>
          <Text id="summary" variant="summary">Write your interface in Entaxis JSX. Build static HTML and a native app layout from the same checked view.</Text>
          <Row id="actions" variant="actions">
            <Link id="try" href="#examples" variant="button primary">Try the playground</Link>
            <Link id="learn" href="guide.html" variant="button secondary">Read the guide</Link>
          </Row>
        </Column>
        <Host id="figure" name="layers" />
      </Row>
      <Column id="examples" role="section" variant="playground">
        <Column id="studio" variant="wrap">
          <Text id="try-title" role="subheading">Component playground</Text>
          <Text id="try-intro">Choose an example to see its JSX, rendered view and page tree.</Text>
          <Host id="interactive" name="playground" />
        </Column>
      </Column>
      <Column id="workflow" role="section" variant="wrap workflow">
        <Text id="flow-title" role="subheading">From source to screen</Text>
        <Row id="steps" variant="steps">
          <Column id="write">
            <Text id="one" variant="eyebrow">01 / AUTHOR</Text>
            <Text id="write-title" role="title">Describe the view</Text>
            <Text id="write-info">Compose rows, columns, text and links. Keep the words and routes in your application.</Text>
          </Column>
          <Column id="check">
            <Text id="two" variant="eyebrow">02 / CHECK</Text>
            <Text id="check-title" role="title">Bind the data</Text>
            <Text id="check-info">Entaxis checks the component. Missing fields, duplicate keys and unsupported elements stop the build.</Text>
          </Column>
          <Column id="render">
            <Text id="three" variant="eyebrow">03 / RENDER</Text>
            <Text id="render-title" role="title">Choose a target</Text>
            <Text id="render-info">Serve a static page, inspect its tree in a test or open the tutorial with native Linux controls.</Text>
          </Column>
        </Row>
        <Link id="workflow-guide" href="guide.html" variant="inline">Build your first view</Link>
      </Column>
    </Column>
}

/// Show actual source and commands from the example.
component Guide(listings: Listings) {
    <Column id="guide" variant="wrap article">
      <Text id="guide-label" variant="eyebrow">AUTHORING GUIDE</Text>
      <Text id="first" role="heading">Your first view</Text>
      <Text id="intro" variant="summary">Start with one file. Entaxis UI opens index.spec, finds Index and builds a static page.</Text>
      <Code id="build" filename="Terminal" language="Shell">{listings.build}</Code>
      <Text id="setup">The first command creates hello/index.spec. The second writes build/site/index.html. Open that page in your browser.</Text>
      <Host id="example" name="example" />
      <Text id="where">Change world to your name in the Welcome tag and rebuild. The name travels from Index into the heading. The first heading also supplies the browser title.</Text>
      <Code id="verify" filename="Terminal" language="Shell">{listings.verify}</Code>
      <Text id="checks">Test runs the publish scenario. Tree prints the page before HTML rendering. Use entaxis-ui info hello to inspect the compiler inputs.</Text>
      <Text id="basics" role="subheading">Compose your own components</Text>
      <Text id="components">Import entaxis-ui-kit for Heading, Subheading, Paragraph, Badge, TextLink, LinkButton, InfoCard and Code. Put content between the tags and configuration in attributes. Give each element a unique ID. Inside a list, put the key on a wrapper around the component.</Text>
      <Link id="visit-kit" href="components.html" variant="inline">Browse the component library</Link>
      <Text id="custom">In hello/index.spec, add a component next to Welcome and call it from Index. The compiler discovers the components in package app. Use a Column, Row or Grid from entaxis-ui-jsx to group them.</Text>
      <Text id="themes" role="subheading">Make a theme</Text>
      <Text id="palette">The starter uses the light theme. To change it, add theme.spec next to index.spec. Start with kit_theme() or kit_dark_theme() and override the tokens you want.</Text>
      <Host id="change" name="theme" />
      <Text id="tokens">KitTheme defines the background, surface, ink, accent and on_accent colors as RGB triples. Space and radius are logical pixels. The compiler checks the ranges and foreground contrast before it writes theme.css.</Text>
      <Text id="forms" role="subheading">Connect a form</Text>
      <Text id="profile">The profile-edit contract in examples/form/entaxis-ui-form.spec offers a snapshot and a submit operation. The view lives in examples/form/entaxis-ui-form-site.spec. The editor starts disabled. A trusted host supplies the session and the form fetches the allowed fields from GET /profile.</Text>
      <Code id="save" filename="Terminal · bundle root" language="Shell">entaxis-ui simulate examples/form</Code>
      <Text id="secure">The binding in examples/form/assets/editor.js sends a value and revision to POST /profile. The system checks the caller, revision and input. Only a matching directory reply can commit a handle. A stale edit prompts a refresh. Keep keys, tokens and raw state out of the page and its logs.</Text>
      <Text id="storage">The example keeps state in memory. An application can load its record from a store or an API and apply the same projection. Keep the revision check and write together in the authoritative store.</Text>
      <Text id="explore" role="subheading">Explore possible edits</Text>
      <Code id="derive" filename="Terminal · bundle root" language="Shell">{listings.derive}</Code>
      <Text id="paths">Derive generates cases for accepted edits, refusals and guards. Random walks exercise transitions in the form model. These checks cover the declared inputs. A browser test checks the HTTP service and controls together.</Text>
      <Text id="fit" role="subheading">Compare layout choices</Text>
      <Text id="search-intro">The model in spec/entaxis-ui-fitting.spec counts rows at viewport widths from 320 to 1440 pixels. Find breakpoints that keep multi-column cards at least 320 pixels wide.</Text>
      <Code id="grid" filename="Terminal" language="Shell">{listings.grid}</Code>
      <Text id="trace">Optimize checks all 42 pairs. Hill climbing starts with the existing layout and keeps changes that reduce the row count. Compare the returned layout with the full search before adopting it.</Text>
      <Text id="limits" role="subheading">What works today</Text>
      <Text id="scope">The page profile supports rows, columns, grids, text, local links and registered host content. Use typed component calls, a keyed Each for lists and If for a boolean choice.</Text>
      <Text id="limits-copy">Bindings read named fields. Page expressions that call functions are outside this profile. The native tutorial uses Qt 6. Search and interactive exercises depend on the target.</Text>
      <Link id="next" href="source.html" variant="button primary">Read the site source</Link>
    </Column>
}

/// The examples are live instances of the components in the starter kit.
component Library() {
    <Column id="library" variant="wrap catalogue">
      <Text id="library-label" variant="eyebrow">ENTAXIS UI / KIT</Text>
      <Text id="library-title" role="heading">Component library</Text>
      <Text id="library-intro" variant="summary">See each component beside its JSX. Switch themes to compare the same view in light and dark.</Text>
      <Gallery />
      <Link id="compose" href="guide.html" variant="inline">Build your own component</Link>
    </Column>
}

/// Source comes straight from the Entaxis package loaded by this build.
component SourcePage() {
    <Column id="listing" variant="wrap article">
      <Text id="source-label" variant="eyebrow">SITE SOURCE</Text>
      <Text id="source-title" role="heading">Inside this page</Text>
      <Text id="source-note" variant="summary">The navigation, homepage, component library and guide share one JSX file. The web target supplies the illustration, code samples and controls.</Text>
      <Host id="code" name="listing" />
      <Link id="back" href="index.html" variant="inline">Back to overview</Link>
    </Column>
}
