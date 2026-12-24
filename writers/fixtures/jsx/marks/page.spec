spec 0.1

# The page of the synthetic marks screen Marks.jsx, which the reader writes
# as the component `marks` of the package `marks`, the one it is read into
# and this page declares (records/console-design.md D73). Its entry takes the
# service view of the model (ui::Service), whose types each hold their
# machine as a state graph (ServiceType.graph, D121). The page shows the mode
# of its theme the reader's system prefers (D86), so a browser test sees the
# graph's marks and legend in both modes (D168). As console/page.spec, it is
# library source in spec 0.1: no JSX form writes a page.

package marks

use ui::{Argument, Page}

marksPage : Page {
    file = "marks.html"
    title = "Marks"
    language = "en"
    entry = marks
    mode = System
    arguments = [marksPage_title]
}

marksPage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Marks"
}
