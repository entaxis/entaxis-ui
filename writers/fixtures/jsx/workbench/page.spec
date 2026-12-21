spec 0.1

# The page of the synthetic screen Workbench.jsx, which the reader writes as
# the component `workbench` (records/console-design.md D140) of the package
# `workbench`, the one it is read into and this page declares (D73). Its
# entry's parameter `service` takes the service view of the model the page
# is built with, which gives no argument. As console/page.spec, it is
# library source in spec 0.1: no JSX form writes a page.

package workbench

use ui::{Page}

workbenchPage : Page {
    file = "workbench.html"
    title = "Workbench"
    language = "en"
    entry = workbench
}
