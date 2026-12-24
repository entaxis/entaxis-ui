spec 0.1

# The pages of the synthetic screens Links.jsx and About.jsx, which the
# reader writes as the components `links` and `about` of the package
# `links`, the one they are read into and these pages declare
# (records/console-design.md D73). `links.html` takes every issue of the
# model beside it (model.spec, package `tracker`; D170) and links to an
# anchor of itself, to `guide/about.html`, to the file the build ships
# beside the pages, which this unit declares as a resource, and from each
# issue's row to the external address its entry's parameter `tracker`
# holds, which a page may give as an argument (D172). `guide/about.html`
# lies below the site's root directory and links back. Both show the mode
# the reader's system prefers (D86), so a browser test sees the cards of the
# chapters in both modes. The page gives the name of its fourth chapter,
# which holds markup, as an argument: a default takes no `&` (D84). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package links

use ui::{Argument, Page}

issuesFile : Resource {
    path = "files/issues.csv"
    media = "text/csv"
}

linksPage : Page {
    file = "links.html"
    title = "Links"
    language = "en"
    entry = links
    mode = System
    arguments = [linksPage_issues, linksPage_chapter]
}

linksPage_issues : Argument {
    parameter = "issues"
    form = Instances
}

linksPage_chapter : Argument {
    parameter = "chapter"
    form = Literal
    literal = "<img src=x onerror=alert(1)> & 'chapter'"
}

aboutPage : Page {
    file = "guide/about.html"
    title = "About"
    language = "en"
    entry = about
    mode = System
}
