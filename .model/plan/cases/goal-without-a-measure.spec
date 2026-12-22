spec 0.1

# A goal that names no measure is refused.
# expect check-failed at caseGoal: nonempty(measures)

package uiplan

caseGoal : Goal {
    id = "case-goal"
    title = "A goal nobody can measure."
    measures = []
}
