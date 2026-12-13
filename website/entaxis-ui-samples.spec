/// Three small views behind the live examples. The site prints these same declarations.
package entaxis-ui-samples;
use entaxis-ui-jsx;

/// An introduction in three lines.
component Welcome(name: String) {
    <Column id="welcome" variant="welcome">
      <Text id="note" variant="eyebrow">FIRST STEPS</Text>
      <Text id="greet" role="title">Hello, {name}.</Text>
      <Link id="start" href="guide.html">Start reading</Link>
    </Column>
}

/// Each result keeps a stable identity.
component Lessons(topics: List<String>) {
    <Column id="lessons" variant="lessons">
      <Text id="list-title" role="title">Reading list</Text>
      <Each of={topics} as="topic">
        <Text id="item" key={topic}>{topic}</Text>
      </Each>
    </Column>
}

/// Only the selected branch is evaluated.
component Progress(done: Bool) {
    <Column id="progress" variant="progress">
      <Text id="progress-label" variant="eyebrow">BUILD STATUS</Text>
      <If test={done}>
        <Text id="ready" role="title">Ready to publish</Text>
        <Else>
          <Text id="busy">Building…</Text>
        </Else>
      </If>
    </Column>
}
