spec 0.1

# The records the synthetic screen Past.jsx reads (records/console-design.md
# D219): the requests of a day, none where nothing was measured; a balance,
# whose numbers below 0 a page holds as texts; and the answer of a service
# with a figure and its past, and the pages it counts. The record of a page has
# the name of a type of the IR, ui::Loaded: the package tells the two apart.

package shop

type Load {
    at : Text
    value : Option<Natural>
}

type Balance {
    at : Natural
    value : Text
}

type Visit {
    at : Text
    value : Option<Natural>
}

type Loaded {
    name : Text
    visits : Natural

    check identity(name)
}

type Visits {
    now : Natural
    past : List<Visit> = []
    pages : List<Loaded> = []
}

type Report {
    loads : List<Load> = []
    gaps : List<Load> = []
    single : List<Load> = []
    level : List<Load> = []
    balance : List<Balance> = []
    none : List<Balance> = []
}

load1 : Load {
    at = "2026-03-01"
    value = 310
}

load2 : Load {
    at = "2026-03-02"
    value = 342
}

load3 : Load {
    at = "2026-03-03"
    value = 335
}

load4 : Load {
    at = "2026-03-04"
    value = 368
}

load5 : Load {
    at = "2026-03-05"
    value = 351
}

load6 : Load {
    at = "2026-03-06"
    value = 390
}

load7 : Load {
    at = "2026-03-07"
    value = 377
}

load8 : Load {
    at = "2026-03-08"
    value = 412
}

gap1 : Load {
    at = "2026-03-01"
    value = 80
}

gap2 : Load {
    at = "2026-03-02"
    value = 120
}

gap3 : Load {
    at = "2026-03-03"
    value = absent
}

gap4 : Load {
    at = "2026-03-04"
    value = absent
}

gap5 : Load {
    at = "2026-03-05"
    value = 60
}

gap6 : Load {
    at = "2026-03-06"
    value = 96
}

single1 : Load {
    at = "2026-03-01"
    value = 7
}

level1 : Load {
    at = "2026-03-01"
    value = 5
}

level2 : Load {
    at = "2026-03-02"
    value = 5
}

level3 : Load {
    at = "2026-03-03"
    value = 5
}

balance1 : Balance {
    at = 1
    value = "2.0"
}

balance2 : Balance {
    at = 2
    value = "-1.25"
}

balance3 : Balance {
    at = 3
    value = "-8.0"
}

balance4 : Balance {
    at = 4
    value = "-3.5"
}

report : Report {
    loads = [load1, load2, load3, load4, load5, load6, load7, load8]
    gaps = [gap1, gap2, gap3, gap4, gap5, gap6]
    single = [single1]
    level = [level1, level2, level3]
    balance = [balance1, balance2, balance3, balance4]
}
