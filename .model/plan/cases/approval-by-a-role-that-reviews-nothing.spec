spec 0.1

# An epic approved by a role that reviews nothing is refused.
# expect check-failed at caseApproval: contains(approval.may, Review)

package uiplan

caseApproval : Epic {
    id = "case-approval"
    title = "Work reviewed by nobody who may."
    milestone = boundary
    approval = engineer
    scenarios = ["ui-proof/Case#approval"]
}
