spec 0.1

# The records the synthetic screen Depot.jsx reads (records/console-design.md
# D220 to D222): parcels on their way through a depot, each with its steps; the
# scans of a day, each with the time it began and, once it ended, the time it
# did; the trips of its vans, whose figures are absent where nothing was
# measured (D222); and the answer of a service with those of today and its own
# time.

package yard

type Stage = Waiting | Here | Passed | Failed | Stopped

type Step {
    name : Text
    state : Stage
}

type Parcel {
    name : Text
    steps : List<Step> = []

    check name != ""
    check identity(name)
}

type Result = Going | Fine | Damaged

type Scan {
    number : Natural
    what : Text
    begun : Natural
    ended : Option<Natural> = absent
    result : Result = Going

    check identity(number)
}

type Trip {
    name : Text
    begun : Natural
    stops : Option<Natural> = absent
    waited : Option<Natural> = absent
    load : Option<Natural> = absent
    cost : Option<Decimal> = absent
    result : Result = Going

    check identity(name)
}

type Parcels {
    at : Natural
    parcels : List<Parcel> = []
    scans : List<Scan> = []
    trips : List<Trip> = []

    check unique(scans)
    check unique(trips)
}

trip1 : Trip {
    name = "North 1"
    begun = 1798000000000
    stops = 4
    waited = 88000
    load = 2600
    cost = 1409.5
    result = Fine
}

trip2 : Trip {
    name = "North 2"
    begun = 1798000060000
    stops = 12
    waited = 5400000
    load = 940
    cost = 86.25
    result = Damaged
}

trip3 : Trip {
    name = "South 1"
    begun = 1797999000000
    stops = 0
    load = 11800
    result = Fine
}

trip4 : Trip {
    name = "South 2"
    begun = 1798000120000
}

scan1 : Scan {
    number = 1
    what = "Scan the label"
    begun = 1798000000000
    ended = 1798000000020
    result = Fine
}

scan2 : Scan {
    number = 2
    what = "Weigh the parcel"
    begun = 1798000004000
    ended = 1798000092000
    result = Damaged
}

step11 : Step {
    name = "Receive"
    state = Passed
}

step12 : Step {
    name = "Weigh"
    state = Passed
}

step13 : Step {
    name = "Sort"
    state = Here
}

step14 : Step {
    name = "Hand over"
    state = Waiting
}

parcel1 : Parcel {
    name = "P-101"
    steps = [step11, step12, step13, step14]
}

step21 : Step {
    name = "Receive"
    state = Passed
}

step22 : Step {
    name = "Weigh"
    state = Failed
}

step23 : Step {
    name = "Sort"
    state = Waiting
}

step24 : Step {
    name = "Hand over"
    state = Waiting
}

parcel2 : Parcel {
    name = "P-102"
    steps = [step21, step22, step23, step24]
}

step31 : Step {
    name = "Receive"
    state = Passed
}

step32 : Step {
    name = "Weigh"
    state = Passed
}

step33 : Step {
    name = "Sort"
    state = Passed
}

step34 : Step {
    name = "Hand over"
    state = Passed
}

parcel3 : Parcel {
    name = "P-103"
    steps = [step31, step32, step33, step34]
}

step41 : Step {
    name = "Receive"
    state = Stopped
}

step42 : Step {
    name = "Weigh"
    state = Waiting
}

step43 : Step {
    name = "Sort"
    state = Waiting
}

step44 : Step {
    name = "Hand over"
    state = Waiting
}

parcel4 : Parcel {
    name = "P-104"
    steps = [step41, step42, step43, step44]
}
