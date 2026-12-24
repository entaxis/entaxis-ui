spec 0.1

# The pages of the synthetic screens beside it, which the reader writes as the
# components `lights`, `command` and `ships` of the package `harbour`: what is
# wider than its place on a narrow page (records/console-design.md D228).

package harbour

use ui::{Page}

lightsPage : Page {
    file = "harbour.html"
    title = "Harbour"
    language = "en"
    entry = lights
}

commandPage : Page {
    file = "command.html"
    title = "Harbour"
    language = "en"
    entry = command
}

shipsPage : Page {
    file = "ships.html"
    title = "Harbour"
    language = "en"
    entry = ships
}
