spec 0.1

# Two epics that wait for each other are refused.
# expect check-failed at caseFirst: reachedFrom

package uiplan

caseFirst : Epic {
    id = "case-first"
    title = "The first of two."
    milestone = boundary
    depends = [caseSecond]
    scenarios = ["ui-proof/Case#first"]
}

caseSecond : Epic {
    id = "case-second"
    title = "The second of two."
    milestone = boundary
    depends = [caseFirst]
    scenarios = ["ui-proof/Case#second"]
}
