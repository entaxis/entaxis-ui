spec 0.1

# An epic that waits for one of a later milestone is refused.
# expect check-failed at caseEpic: all d in depends

package uiplan

caseEpic : Epic {
    id = "case-epic"
    title = "Work of the first milestone that waits for the last."
    milestone = boundary
    depends = [native]
    scenarios = ["ui-proof/Case#later"]
}
