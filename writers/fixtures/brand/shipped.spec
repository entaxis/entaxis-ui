spec 0.1

# A synthetic overlay whose icon and font the build ships with the page
# (records/console-design.md D194): the page icon icon.svg and, for the face
# of the body's text, the font example-blocks.ttf. The font is made for this
# fixture and installed nowhere: each printable ASCII character is one square
# as wide as the font is high, so a page that shows it has lines of a width
# no other font gives. The overlay has no brand's name, which neither needs.

package shipped

use ui::{FontFile, Overlay, Token}

exampleShipped : Overlay {
    icon = exampleIcon
    fonts = [exampleBlocks]
    tokens = [blocksFace]
}

exampleIcon : Resource {
    path = "icon.svg"
    media = "image/svg+xml"
}

exampleBlocks : FontFile {
    family = "Example Blocks"
    source = exampleBlocksFile
}

exampleBlocksFile : Resource {
    path = "example-blocks.ttf"
    media = "font/ttf"
}

blocksFace : Token {
    name = "font-body"
    kind = Typography
    face = "Example Blocks, sans-serif"
}
