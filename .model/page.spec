spec 0.1

# A published page (0.6.x entaxis-ui-publication Document and the files of
# its producers): the file a writer emits, its title, the entry component it
# projects and the theme of its appearance.

package ui

type Page {
    file : Text
    title : Text
    entry : Component
    theme : Theme = kitTheme

    check trim(title) != ""
    # A document of the site's root directory (`index.html`).
    check endsWith(file, ".html")
    check count(split(file, "/")) == 1
    # Open: the file is a page-safe document name ^[a-zA-Z0-9_-]+[.]html$.
    # Needs a built-in that matches a text pattern.
    check pageFile(file)
}
