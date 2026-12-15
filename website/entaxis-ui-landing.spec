/// The Entaxis UI site, authored as portable views.
package entaxis-ui-landing;
use entaxis-ui-jsx, entaxis-ui-kit, entaxis-ui-gallery;

/// Preserve line breaks and JSX syntax when passing text to Code.
struct Listings {
    build: String,
    compose: String,
    verify: String,
    inspect: String,
    derive: String,
    browser: String,
    books: String,
    shelf: String,
    grid: String,
}

/// The SDK supplies the command. The website, form and Shelf examples use the source checkout.
fn guide_listings() -> Listings {
    {
        build: "entaxis-ui init hello\nentaxis-ui build hello",
        compose: "component Index() {\n    <Column id=\"greeting\">\n      <Welcome name=\"Ada\" \
            />\n      <Badge id=\"status\">Ready</Badge>\n    </Column>\n}",
        verify: "entaxis-ui test hello\nentaxis-ui tree hello",
        inspect: "entaxis-ui info hello\nentaxis-ui render hello\nentaxis-ui build website --out \
            build/docs\nentaxis-ui tree website --page guide.html",
        browser: "tools=\"$ENTAXIS_HOME/entaxis-ui/browser\"\nnpm install --prefix \"$tools\" \
            --no-save --ignore-scripts \
            playwright@1.65.0\n\"$tools/node_modules/.bin/playwright\" install \
            chromium-headless-shell",
        books: "cp -R \"$ENTAXIS_HOME/entaxis-ui/examples/books\" ./books\nentaxis-ui dev books \
            --ui",
        shelf: "node runner/review.mjs --examples build/books\nentaxis-ui dev build/books/served \
            --ui",
        derive: "entaxis-ui derive examples/form\nentaxis-ui random-walk examples/form --walks \
            100 --depth 5",
        grid: "entaxis-ui optimize --param min_card=320\nentaxis-ui hill-climb --param \
            min_card=320",
    }
}

/// The logo returns to the overview. The gallery and source belong to the reference.
component Site(home: Bool, guide: Bool, library: Bool, reference: Bool, playground: Bool,
    climb: Bool, listings: Listings) {
    <Column id="document" role="document">
      <Link id="skip" href="#content" variant="skip">Skip to content</Link>
      <Row id="top" role="header" variant="wrap bar">
        <Link id="brand" href="index.html" variant="brand">Entaxis UI</Link>
        <Row id="menu" role="navigation" variant="nav" label="Site">
          <Link id="read" href="guide.html">Get started</Link>
          <Link id="reference-link" href="reference.html">Reference</Link>
          <Link id="demo" href="playground.html">Playground</Link>
          <Host id="try-studio" name="studio" />
        </Row>
      </Row>
      <Column id="content" role="main">
        <If test={home}>
          <Overview />
          <Else>
            <If test={guide}>
              <Guide listings={listings} />
              <Else>
                <If test={reference}>
                  <Reference listings={listings} />
                  <Else>
                    <If test={playground}>
                      <PlaygroundPage />
                      <Else>
                        <If test={climb}>
                          <ClimbPage />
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
        <Link id="footer-source" href="source.html">View site source</Link>
      </Row>
    </Column>
}

/// Build an app, try a visible layout search and inspect this site's own results.
component Overview() {
    <Column id="home">
      <Row id="hero" variant="wrap hero">
        <Column id="pitch">
          <Text id="label" variant="eyebrow">ENTAXIS UI</Text>
          <Text id="headline" role="heading">Build an app. Evolve its UI.</Text>
          <Text id="summary" variant="summary">Write screens in Entaxis JSX. Studio tries new layouts, measures scrolling and replays user actions.</Text>
          <Row id="actions" variant="actions">
            <Link id="learn" href="guide.html" variant="button primary">Get started</Link>
            <Link id="watch" href="climb.html" variant="button secondary">Watch a grid evolve</Link>
          </Row>
        </Column>
        <Host id="figure" name="layers" />
      </Row>
      <Row id="products" role="navigation" label="Explore Entaxis UI" variant="wrap nav">
        <Link id="ui-link" href="#ui">UI</Link>
        <Link id="kit-link" href="#kit">Kit</Link>
        <Link id="web-link" href="#web">Web</Link>
        <Link id="studio-link" href="#studio">Studio</Link>
        <Link id="sdk-link" href="#sdk">SDK</Link>
      </Row>
      <AppGuide />
      <StudioGuide />
      <Column id="installation" role="section" variant="wrap workflow">
        <Text id="sdk" role="subheading">Entaxis UI SDK</Text>
        <Text id="sdk-tools" variant="summary">Install the libraries, the entaxis-ui command, Studio and the Books editor in one add-on. Build your first page without a source checkout.</Text>
        <Link id="workflow-guide" href="guide.html" variant="inline">Install the SDK and build a page</Link>
      </Column>
    </Column>
}

/// Keep the portable model, reusable controls and browser integration distinct.
component AppGuide() {
    <Column id="workflow" role="section" variant="wrap workflow">
      <Text id="flow-title" role="subheading">From JSX to a working app</Text>
      <Row id="steps" variant="steps">
        <Column id="write">
          <Text id="ui" variant="eyebrow">ENTAXIS UI</Text>
          <Text id="write-title" role="title">Model the screen</Text>
          <Text id="write-info">Bind JSX controls to state and actions in an Entaxis system. The Books editor uses one model for the browser and headless tests.</Text>
          <Link id="try" href="playground.html" variant="inline">Edit JSX in the playground</Link>
        </Column>
        <Column id="check">
          <Text id="kit" variant="eyebrow">UI KIT</Text>
          <Text id="check-title" role="title">Compose the editor</Text>
          <Text id="check-info">Put a choice inside a form and open it in a dialog. Reuse those controls and a shared theme across screens.</Text>
          <Link id="open-kit" href="components.html" variant="inline">Browse the component kit</Link>
        </Column>
        <Column id="render">
          <Text id="web" variant="eyebrow">ENTAXIS WEB</Text>
          <Text id="render-title" role="title">Connect a service</Text>
          <Text id="render-info">Publish HTML or bind a form to HTTP operations. In Shelf, Studio adds a book and checks that it survives a service restart.</Text>
          <Link id="open-web" href="reference.html" variant="inline">Explore app bindings</Link>
        </Column>
      </Row>
    </Column>
}

/// A measured example and the limits of the hosted, read-only review.
component StudioGuide() {
    <Column id="improvement" role="section" variant="wrap workflow">
      <Text id="studio" variant="eyebrow">UI STUDIO</Text>
      <Text id="study-title" role="subheading">Less scrolling, same button sizes</Text>
      <Text id="study" variant="summary">In our first study of this site, Studio cut scrollable height by a median of 92 pixels across 126 layout comparisons.</Text>
      <Host id="read-study" name="study" />
      <Row id="studio-steps" variant="steps">
        <Column id="measure">
          <Text id="baseline" variant="eyebrow">01 / MEASURE</Text>
          <Text id="measure-title" role="title">Set the goal</Text>
          <Text id="measure-info">We wanted shorter pages. Studio measured the distance to each control at phone, tablet and desktop widths.</Text>
        </Column>
        <Column id="search-layouts">
          <Text id="search-label" variant="eyebrow">02 / SEARCH</Text>
          <Text id="search-title" role="title">Keep controls usable</Text>
          <Text id="search-info">The first proposal shrank four links from 52 to 48 pixels. We kept the original sizes and let Studio try other spacing.</Text>
        </Column>
        <Column id="verify-layouts">
          <Text id="verify-label" variant="eyebrow">03 / VERIFY</Text>
          <Text id="verify-title" role="title">Review the change</Text>
          <Text id="verify-info">Compare screenshots and measurements. Local Studio replays keyboard checks on both versions. A regression blocks acceptance. You decide what to save.</Text>
        </Column>
      </Row>
      <Text id="studio-invite">Choose Evolve UI to try a change to this site. The preview stays in your tab.</Text>
      <Host id="open-studio" name="studio" variant="inline" label="Open this site in Studio" />
    </Column>
}

/// Build the starter, compose two components and apply an optional theme.
component Guide(listings: Listings) {
    <Column id="guide" variant="wrap article">
      <Text id="guide-label" variant="eyebrow">GET STARTED</Text>
      <Text id="first" role="heading">Your first page</Text>
      <Text id="intro" variant="summary">Build a greeting, add a badge and change its color. You can open the finished page directly in a browser.</Text>
      <Text id="create" role="subheading">1. Build the starter</Text>
      <Text id="prepare">Install Entaxis 0.7.3 and the Entaxis UI 0.6.0 SDK for the same Linux or macOS target. The Apple silicon build has not been verified on a Mac. Add the bin directory to PATH, then run these commands in your project directory.</Text>
      <Host id="install" name="installation" />
      <Code id="build" filename="Terminal" language="Shell">{listings.build}</Code>
      <Text id="setup">Open build/site/index.html. You should see “Hello, world.” The entire page comes from this file.</Text>
      <Host id="example" name="example" />
      <Text id="basics" role="subheading">2. Change the greeting</Text>
      <Text id="where">In hello/index.spec, change world to Ada in the Welcome tag. Run entaxis-ui build hello again and refresh the page. Both the heading and the browser title should read “Hello, Ada.”</Text>
      <Text id="conventions">The compiler starts with Index() in package app. It finds Welcome in the same package and passes the name you wrote. The first heading supplies the page title.</Text>
      <Text id="compose-title" role="subheading">3. Add a badge</Text>
      <Text id="custom">Import entaxis-ui-jsx alongside entaxis-ui-kit to group elements in a Column. Keep Welcome and replace Index with this version.</Text>
      <Code id="compose-example" filename="hello/index.spec" language="Entaxis JSX">{listings.compose}</Code>
      <Text id="components">Rebuild to see Ready below the greeting. Give each element a unique ID. Put the words between the tags and settings in attributes.</Text>
      <Link id="visit-kit" href="components.html" variant="inline">Browse the component library</Link>
      <Text id="themes" role="subheading">4. Change the accent</Text>
      <Text id="palette">The starter uses the light theme by default. To turn the badge blue, add this optional file beside index.spec and rebuild.</Text>
      <Host id="change" name="theme" />
      <Text id="checks">Test runs the publish scenario. Tree prints the page before HTML rendering. Look for the heading and badge in the same order as in your browser.</Text>
      <Code id="verify" filename="Terminal" language="Shell">{listings.verify}</Code>
      <Text id="build-app" role="subheading">5. Run a working editor</Text>
      <Text id="editor-guide">The SDK includes a working app called Books. In a directory with no books folder, copy the example and start Studio. Open the local address the command prints.</Text>
      <Code id="open-books" filename="Terminal" language="Shell">{listings.books}</Code>
      <Text id="editor-experiment">In Live preview, select Edit Northanger Abbey. Choose On loan and press Escape. The book should still be Available, with focus back on the edit button. Repeat the change and choose Save. This time the list should show On loan.</Text>
      <Text id="editor-automation">To check this automatically, follow Run Books locally in Reference. Studio derives keyboard paths from the model and reports where the browser disagrees.</Text>
      <Row id="continue" variant="actions">
        <Link id="next" href="reference.html" variant="button primary">Read the reference</Link>
        <Link id="edit" href="playground.html" variant="button secondary">Open playground</Link>
      </Row>
    </Column>
}

/// Sections are addressable without a client-side router.
component Reference(listings: Listings) {
    <Column id="reference" variant="wrap manual">
      <Column id="ref-head">
        <Text id="reference-label" variant="eyebrow">ENTAXIS UI</Text>
        <Text id="reference-title" role="heading">Reference</Text>
        <Text id="reference-intro" variant="summary">Build screens with UI Kit, connect an app with Entaxis Web and use Studio to check behavior and compare layouts.</Text>
      </Column>
      <Row id="ref-layout">
        <Column id="contents" role="navigation" label="On this page">
          <Link id="components-nav" href="#components">Components</Link>
          <Link id="tools-nav" href="#tools">Tooling</Link>
          <Link id="data-nav" href="#data">Web and data</Link>
          <Link id="forms-nav" href="#forms">Forms and access</Link>
          <Link id="explore-nav" href="#explore">Scenarios</Link>
          <Link id="fit-nav" href="#fit">Layout search</Link>
          <Link id="advanced-nav" href="#advanced">Custom projects</Link>
        </Column>
        <Column id="topics" variant="article">
          <Text id="components" role="subheading">Components</Text>
          <Text id="kit">Import entaxis-ui-kit. Stack, Inline, Tiles and Card take nested components. Use Tabs with a labelled Tab per panel. Readers can switch by tapping a label or using the arrow keys.</Text>
          <Text id="kit-text">Put plain text inside Heading, Subheading, Paragraph, Badge, TextLink, LinkButton and InfoCard. Give Code a filename, a language and a text body. Pass source containing markup as a string field.</Text>
          <Link id="components-link" href="components.html" variant="inline">See all components and their JSX</Link>
          <Text id="structure" role="title">Layout and navigation</Text>
          <Text id="vocabulary">Import entaxis-ui-jsx for Column, Row, Grid, Text and Link. Give each component one root. The starter accepts links to index.html or to an existing ID on the page, such as #title.</Text>
          <Text id="theme-options" role="title">Themes</Text>
          <Text id="tokens">In theme.spec, return a KitTheme from page_theme() in package app-theme. Start with kit_theme() or kit_dark_theme(). Background, surface, ink, accent and on_accent use RGB triples. Space and radius accept integers from 0 to 64. The build checks color ranges and contrast before writing theme.css.</Text>
          <Text id="tools" role="subheading">Tooling</Text>
          <Text id="commands">The SDK provides entaxis-ui. Run info and render beside the hello project from Get started. The last two commands use the website directory in the matching source checkout.</Text>
          <Code id="inspect" filename="Terminal" language="Shell">{listings.inspect}</Code>
          <Text id="inputs">Info lists the entry point and packages. Render prints HTML. Tree prints JSON. Both default to index.html and accept --page for another page.</Text>
          <Text id="outputs">Build writes the site to build/site or the directory named by --out. Put public files in assets/. Use a separate output directory per project. If you edit generated files, the next build refuses to replace them.</Text>
          <Text id="tests">Test runs the selected scenario, which defaults to publish. Use --system and --scenario to choose another system and scenario.</Text>
          <Text id="data" role="subheading">Entaxis Web and data bindings</Text>
          <Text id="web-target">The Web renderer turns a checked UI tree into HTML. Entaxis Web assembles pages, assets and themes. Its optional HTTP bindings connect screens to service operations. A separate web framework package is still planned.</Text>
          <Text id="web-example">For a connected form, declare the read and write operations on the service. Bind fields to the request and check the saved result with a fresh read. Shelf from source demonstrates this with a disposable service.</Text>
          <Text id="bindings">Define typed component arguments. Bind a field or a path such as reader.name inside braces. Compute values in Entaxis functions before passing them to a view. Bound text is escaped and its contents are never evaluated again.</Text>
          <Text id="loops">If reads a boolean field. Each iterates over a list and takes one child with a stable key. Keys must be unique strings within the list. Use letters, digits, underscores or hyphens. To repeat a kit component, wrap it in a keyed Column.</Text>
          <Text id="forms" role="subheading">Forms and access</Text>
          <Text id="controls">Group TextField and Checkbox inside a labelled Form. SubmitButton submits the form. Use ActionButton for other actions and AccessNotice for status updates. Controls start disabled until a host connects them.</Text>
          <Text id="visibility">Access takes a boolean allowed value and a denied message. Only the selected branch enters the page tree. Keep private data out of the source and build inputs. The service must check every read and write.</Text>
          <Link id="form-components" href="components.html" variant="inline">See Form and Access in the library</Link>
          <Text id="profile">The profile-edit contract in examples/form/entaxis-ui-form.spec offers a snapshot and a submit operation. The editor starts disabled. A trusted host authenticates the requests. GET /profile returns only the fields the caller can see.</Text>
          <Text id="secure">The adapter in examples/form/assets/editor.js sends a value and revision to POST /profile. The system checks the caller, revision and input. Only a signed directory decision for the pending revision can commit a handle.</Text>
          <Text id="storage">The demo uses test identities and memory. When reading from a store or an API, give the view an authorized snapshot. Keep the revision check and write together in the store. Keep credentials and raw replies out of the page and its logs.</Text>
          <Text id="explore" role="subheading">Scenarios</Text>
          <Text id="simulation">Simulate prints a trace of a single run. In the form example, try save, refuse or retry. Traces can include internal state. Keep them private.</Text>
          <Code id="save" filename="Terminal · source checkout" language="Shell">entaxis-ui simulate examples/form --scenario save</Code>
          <Text id="scenario-tool" role="subheading">Scenario runner</Text>
          <Code id="test-ui" filename="Terminal · examples/form" language="Shell">entaxis-ui dev --ui</Code>
          <Text id="runner-dev">Save a change to an existing .spec file and watch the live preview rebuild. Switch widths to check a compact screen. Explore states shows how far each search reaches and adds random walks at the last depth.</Text>
          <Text id="runner-guide">Select Run all, then choose retry. Inspect each submit and resolve step. The final measures show two resolved edits. A refused operation can be the expected outcome.</Text>
          <Text id="runner-tuning">Evolve UI compares layouts at three widths. Open a component’s source, inspect the screenshots and check the KPI changes. Try it shows the published keyboard checks at four widths. In local Studio, Verify change replays both versions before you can save a proposal. Undo restores the previous layout.</Text>
          <Text id="verify-guide">For local checks of a published site, open Browser evidence and choose Run keyboard checks. Use the same browser tools as Books.</Text>
          <Text id="runner-stateful" role="subheading">Run Books locally</Text>
          <Text id="runner-proof">Try it replays the published docs. Books lets you check a working editor on your computer. When the dialog closes, keyboard focus should return to the Edit button that opened it.</Text>
          <Text id="books-tools" role="title">1. Set up browser checks</Text>
          <Text id="books-install">The UI add-on includes Books. Set ENTAXIS_HOME to your Entaxis installation and add its bin directory to PATH. For browser checks, use Node.js 22 or newer and install Playwright and Chromium once.</Text>
          <Code id="browser-tools" filename="Terminal · optional browser tools" language="Shell">{listings.browser}</Code>
          <Text id="books-start" role="title">2. Open your copy in Studio</Text>
          <Text id="books-copy">Start in a writable directory with no existing books folder. Copy the example and open the local address printed by the command.</Text>
          <Code id="books-demo" filename="Terminal · project directory" language="Shell">{listings.books}</Code>
          <Text id="books-check" role="title">3. Follow a keyboard walk</Text>
          <Text id="books-walk">Under Stateful interactions, choose Run interactions. Expand browser walks for a screen size. The heading shows seed 104729. Open a walk to see the controls and states in order. A blocked walk names the first failed step.</Text>
          <Text id="books-replay">Choose Source to open the JSX in books-app.spec. Replay repeats the sequence in a fresh browser. If you change the source or color scheme, choose Run interactions again.</Text>
          <Text id="shelf" role="subheading">Shelf from source</Text>
          <Text id="runner-owner">Shelf requires a matching Entaxis UI source checkout. Stop Books and run these commands from the repository root. Shelf refuses a changed session and a duplicate title. Studio checks the corrected write again after restarting the temporary service.</Text>
          <Code id="shelf-demo" filename="Terminal · source checkout" language="Shell">{listings.shelf}</Code>
          <Text id="runner-inventory">For a connected application, compare discovered actions with model, browser and independent readback counts. A preview grants no write access. Actions without a disposable owner stay pending.</Text>
          <Text id="runner-files">For a private offline copy, run entaxis-ui test . --ui. The files include the model source. Run again to pick up edits.</Text>
          <Text id="paths">Derive generates cases for accepted edits, refusals and guards. Random walks exercise transitions in the form model. Both accept --depth to limit exploration.</Text>
          <Code id="derive" filename="Terminal · source checkout" language="Shell">{listings.derive}</Code>
          <Text id="fit" role="subheading">Layout search</Text>
          <Text id="studio-search" role="title">Improve a published site</Text>
          <Text id="studio-goal">Run entaxis-ui dev website --ui in the source checkout. Choose Evolve UI. Studio tries spacing changes across the site at three widths. Review changes shows screenshots and measurements for each page and component.</Text>
          <Text id="studio-approval">With the browser tools installed, choose Verify change. Studio rebuilds both versions and replays keyboard actions at four widths. A smaller control, a longer reach or a missing check can block a shorter layout. Accept saves the verified stylesheet. Undo restores the previous one.</Text>
          <Text id="studio-history">Use KPI history to compare a component with an earlier measurement at the same width. Hosted Studio lets you try changes in the tab. Use local Studio to keep changes and history.</Text>
          <Text id="model-search" role="title">Watch a grid search</Text>
          <Text id="search-intro">The tutorial layout model counts rows at viewport widths from 320 to 1440 pixels. Set min_card to the minimum width of each card in a multi-column layout.</Text>
          <Code id="grid" filename="Terminal" language="Shell">{listings.grid}</Code>
          <Text id="trace">Optimize checks all 42 pairs of breakpoints. Hill climbing starts with the existing layout and keeps changes that reduce the row count. The commands report results without changing your layout.</Text>
          <Link id="fit-demo" href="climb.html" variant="inline">Watch the grid hill climb</Link>
          <Text id="advanced" role="subheading">Custom projects</Text>
          <Text id="configuration">For a custom build, add entaxis.ui.json to the project root. Set system to the package and system name, such as entaxis-ui-site/Site. The scenario defaults to publish. Set flow and journey to choose the model and scenario for simulation.</Text>
          <Text id="publication">The system returns files keyed by path, including index.html, and trees keyed by HTML path. The website project uses this convention to render several pages from a shared layout.</Text>
          <Link id="source" href="source.html" variant="inline">Read the site source</Link>
        </Column>
      </Row>
    </Column>
}

/// The playground binds the editor and its outputs in one host region.
component PlaygroundPage() {
    <Column id="playground" variant="wrap">
      <Text id="playground-title" role="heading">Playground</Text>
      <Text id="try-intro">Edit index.spec or theme.spec and choose Run to see the preview, HTML and page tree.</Text>
      <Column id="interactive" variant="workbench">
        <Tabs id="file" label="Source file">
          <Tab id="index" label="index.spec">
            <Host id="index-editor" name="editor" />
          </Tab>
          <Tab id="theme" label="theme.spec">
            <Host id="theme-editor" name="editor" />
          </Tab>
        </Tabs>
        <Tabs id="result" label="Output">
          <Tab id="preview" label="Preview">
            <Column id="preview-mount" />
          </Tab>
          <Tab id="html-code" label="HTML">
            <Code id="markup" filename="index.html" language="HTML">Building…</Code>
          </Tab>
          <Tab id="tree" label="Page tree">
            <Code id="json" filename="page.json" language="JSON">null</Code>
          </Tab>
        </Tabs>
      </Column>
      <Link id="climb-link" href="climb.html" variant="inline">Try the grid hill climb</Link>
    </Column>
}

/// A separate playground for the tutorial grid's breakpoint search.
component ClimbPage() {
    <Column id="climb" variant="wrap">
      <Text id="climb-title" role="heading">Grid hill climb</Text>
      <Text id="climb-intro">Choose Run to watch Entaxis reduce the number of rows while keeping cards wide enough. Choose Step to inspect one trial at a time.</Text>
      <Host id="search" name="climb" />
    </Column>
}

/// The examples are live instances of the components in the starter kit.
component Library() {
    <Column id="library" variant="wrap catalogue">
      <Text id="library-label" variant="eyebrow">REFERENCE</Text>
      <Text id="library-title" role="heading">Component library</Text>
      <Text id="library-intro" variant="summary">Copy any example into Index() in a starter project. Switch themes to compare the same view in light and dark.</Text>
      <Gallery />
      <Link id="compose" href="reference.html" variant="inline">Back to reference</Link>
    </Column>
}

/// Source comes straight from the Entaxis package loaded by this build.
component SourcePage() {
    <Column id="listing" variant="wrap article">
      <Text id="source-label" variant="eyebrow">REFERENCE</Text>
      <Text id="source-title" role="heading">Site source</Text>
      <Text id="source-note" variant="summary">Every page on this site shares one JSX layout. The web target supplies the illustration, code samples and controls.</Text>
      <Host id="code" name="listing" />
      <Link id="back" href="reference.html" variant="inline">Back to reference</Link>
    </Column>
}
