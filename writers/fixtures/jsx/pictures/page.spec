spec 0.1

# The page of the synthetic screen Sketches.jsx, which the reader writes as
# the component `sketches` of the package `pictures`; it takes every shape of
# the model beside it.

package pictures

use ui::{Argument, Page}

sketchesPage : Page {
    file = "pictures.html"
    title = "Pictures"
    language = "en"
    entry = sketches
    arguments = [sketchesPage_shapes]
}

sketchesPage_shapes : Argument {
    parameter = "shapes"
    form = Instances
}
