spec 0.1

# Two documents of contracts::document below the site's root directory that
# link to each other, as a package declares its documents
# (records/console-design.md D70): the handbook one directory deep, the
# returns two deep with sections down to level 6. Each links the other as a
# document of the site, named from the site's root directory, and the
# returns page links an anchor of its own page and an external address. A
# block shown in two sections takes an ID of its own each time.

use contracts::document::{Block, Document, Row, Run, Section}

handbook : Document {
    path = "handbook/index"
    title = "Shop handbook"
    blocks = [welcome, chapters]
}

welcomeText : Run {
    text = "What the staff of the shop needs, from opening to returns."
}

welcome : Block {
    text = [welcomeText]
}

returnsLink : Run {
    kind = Link
    text = "Returns"
    href = "handbook/shop/returns.html"
}

refundsLink : Run {
    kind = Link
    text = "Refunds"
    href = "handbook/shop/returns.html#returns.refunds"
}

chapters : Block {
    kind = Bullets
    items = [[returnsLink], [refundsLink]]
}

returns : Document {
    path = "handbook/shop/returns"
    title = "Returns"
    blocks = [scope]
    sections = [accept]
}

scopeStart : Run {
    text = "How the shop takes goods back. Read "
}

scopeHandbook : Run {
    kind = Link
    text = "the handbook"
    href = "handbook/index.html"
}

scopeMiddle : Run {
    text = " first, then "
}

scopeRefunds : Run {
    kind = Link
    text = "the refunds"
    href = "#returns.refunds"
}

scopeEnd : Run {
    text = "."
}

scope : Block {
    text = [scopeStart, scopeHandbook, scopeMiddle, scopeRefunds, scopeEnd]
}

accept : Section {
    title = "Accepting a return"
    blocks = [acceptSteps, acceptCommand, contact]
    sections = [refunds]
}

stepReceipt : Run {
    text = "Ask for the receipt"
}

stepCheck : Run {
    text = "Check the goods"
}

stepRecord : Run {
    text = "Record the return with "
}

stepRecordCommand : Run {
    kind = Code
    text = "shop return"
}

acceptSteps : Block {
    kind = Numbered
    items = [[stepReceipt], [stepCheck], [stepRecord, stepRecordCommand]]
}

acceptCommandText : Run {
    text = "shop return --receipt 1042\nshop refund 1042\n"
}

acceptCommand : Block {
    kind = Code
    text = [acceptCommandText]
    language = "shell"
}

contactText : Run {
    text = "Ask the manager on duty when in doubt."
}

contact : Block {
    text = [contactText]
}

refunds : Section {
    title = "Refunds"
    blocks = [refundTable, policy]
    sections = [exceptions]
}

cash : Run {
    text = "Cash"
}

cashBack : Run {
    kind = Strong
    text = "cash"
}

card : Run {
    text = "Card"
}

cardBack : Run {
    text = "the same card"
}

voucher : Run {
    kind = Code
    text = "VOUCHER"
}

voucherBack : Run {
    kind = Emphasis
    text = "a new voucher"
}

cashRow : Row {
    cells = [[cash], [cashBack]]
}

cardRow : Row {
    cells = [[card], [cardBack]]
}

voucherRow : Row {
    cells = [[voucher], [voucherBack]]
}

refundTable : Block {
    kind = Table
    columns = ["Paid with", "Refunded to"]
    rows = [cashRow, cardRow, voucherRow]
}

policyStart : Run {
    text = "The law sets the rest: see the "
}

policyLink : Run {
    kind = Link
    text = "consumer rights"
    href = "https://example.org/consumer-rights"
}

policyEnd : Run {
    text = "."
}

policy : Block {
    kind = Quote
    text = [policyStart, policyLink, policyEnd]
}

exceptions : Section {
    title = "Exceptions"
    blocks = [exceptionList]
    sections = [perishables]
}

opened : Run {
    text = "Opened software"
}

madeToOrder : Run {
    text = "Goods made to order"
}

exceptionList : Block {
    kind = Bullets
    items = [[opened], [madeToOrder]]
}

perishables : Section {
    title = "Perishables"
    sections = [approvals]
}

approvals : Section {
    title = "Approvals"
    blocks = [contact]
}
