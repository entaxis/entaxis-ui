spec 0.1

# A synthetic page of pictures from resources (records/console-design.md
# D161): a raster image, photo.png, written beside the page and named by its
# label; an SVG, mark.svg, written into the page and named by its label; and
# the same SVG as decorative imagery. Both files lie beside this unit and are
# made up for this fixture. The IR is written here by
# hand; an Image a screen writes (D177) is in writers/fixtures/jsx/pictures.

package images

use ui::{Body, Component, Element, Page, Run, Semantics, TextRuns}

photo : Resource {
    path = "photo.png"
    media = "image/png"
}

mark : Resource {
    path = "mark.svg"
    media = "image/svg+xml"
}

imagesPage : Page {
    file = "images.html"
    title = "Pictures"
    language = "en"
    entry = pictures
}

pictures : Component {
    symbol = "Pictures"
    body = pictures_b
}

pictures_b : Body {
    form = Element
    element = pictures_el
}

pictures_el : Element {
    id = "pictures"
    kind = Column
    children = [title_b, photo_b, mark_b, ornament_b]
}

title_b : Body {
    form = Element
    element = title_el
}

title_el : Element {
    id = "title"
    kind = Heading
    text = title_t
    semantics = title_s
}

title_s : Semantics {
    role = Heading
}

title_t : TextRuns {
    runs = [title_r]
}

title_r : Run {
    form = Literal
    literal = "Pictures"
}

photo_b : Body {
    form = Element
    element = photo_el
}

photo_el : Element {
    id = "photo"
    kind = Image
    source = photo
    semantics = photo_s
}

photo_s : Semantics {
    role = Image
    label = photo_t
}

photo_t : TextRuns {
    runs = [photo_r]
}

photo_r : Run {
    form = Literal
    literal = "A blue tile"
}

mark_b : Body {
    form = Element
    element = mark_el
}

mark_el : Element {
    id = "mark"
    kind = Image
    source = mark
    semantics = mark_s
}

mark_s : Semantics {
    role = Image
    label = mark_t
}

mark_t : TextRuns {
    runs = [mark_r]
}

mark_r : Run {
    form = Literal
    literal = "The mark of the pictures page"
}

ornament_b : Body {
    form = Element
    element = ornament_el
}

ornament_el : Element {
    id = "ornament"
    kind = Image
    source = mark
    semantics = ornament_s
}

ornament_s : Semantics {
    decorative = true
}
