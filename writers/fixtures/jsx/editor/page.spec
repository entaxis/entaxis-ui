spec 0.1

# The page of the synthetic editor screen Editor.jsx, which the reader
# writes as the component `editor` (records/console-design.md D129 to D136)
# of the package `editor`, the one it is read into and this page declares
# (D73). As console/page.spec, it is library source in spec 0.1: no JSX form
# writes a page.

package editor

use ui::{Argument, Page}

editorPage : Page {
    file = "editor.html"
    title = "Editor"
    language = "en"
    entry = editor
    arguments = [editorPage_title]
}

editorPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Editor"
}
