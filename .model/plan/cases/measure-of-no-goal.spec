spec 0.1

# A measure no goal names is refused.
# expect check-failed at caseMeasure: contains(g.measures, m)` of `uiplan::Measure` fails

package uiplan

caseMeasure : Measure {
    id = "case-measure"
    title = "A count nobody asked for."
    better = Lower
}
