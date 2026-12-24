spec 0.1

# The page of the synthetic machine screen Machines.jsx, which the reader
# writes as the component `machines` of the package `machine`, the one it
# is read into and this page declares (records/console-design.md D73). Its
# entry takes the service view of the model (ui::Service), whose types each
# hold their machine as a state graph (ServiceType.graph, D121). As
# console/page.spec, it is library source in spec 0.1: no JSX form writes a
# page.

package machine

use ui::{Argument, Page}

machinesPage : Page {
    file = "machines.html"
    title = "Machines"
    language = "en"
    entry = machines
    arguments = [machinesPage_title]
}

machinesPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Machines"
}
