// entaxis-ui-kit.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-kit;
use entaxis-ui-jsx, entaxis-ui-author, entaxis-ui-engine;

/// A named code listing. Syntax colors belong to the renderer.
component Code(id: String, filename: String, language: String, children: html) {
    <Text id={id} label={filename} role="code" variant={language}>{children}</Text>
}

/// The page title.
component Heading(id: String, children: html) {
    <Text id={id} role="heading" variant="kit-heading">{children}</Text>
}

/// A section heading.
component Subheading(id: String, children: html) {
    <Text id={id} role="subheading" variant="kit-subheading">{children}</Text>
}

/// Body text.
component Paragraph(id: String, children: html) {
    <Text id={id} role="paragraph" variant="kit-paragraph">{children}</Text>
}

/// A short, visible label.
component Badge(id: String, children: html) {
    <Text id={id} role="paragraph" variant="kit-badge">{children}</Text>
}

/// A local page or fragment link.
component TextLink(id: String, href: String, children: html) {
    <Link id={id} href={href} variant="kit-text-link">{children}</Link>
}

/// Prominent navigation retains its link semantics.
component LinkButton(id: String, href: String, children: html) {
    <Link id={id} href={href} variant="kit-link">{children}</Link>
}

/// Give each title and paragraph its own ID so it can also be a link target.
component InfoCard(id: String, title_id: String, text_id: String, title: String, children: html) {
    <Column id={id} role="group" variant="kit-card">
      <Subheading id={title_id}>{title}</Subheading>
      <Paragraph id={text_id}>{children}</Paragraph>
    </Column>
}
