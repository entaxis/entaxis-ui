systems 2

// A system of entaxis:systems/2 beside the model in Spec 0.3, whose let
// calls a declared function: the page shows its values and names none of it.
package work;

fn hours_in_all(hours: List<Int>) -> Int { fold(hours, 0, |all, h| all + h) }

system Effort {
    params { hours: List<Int>; people: List<String>; }
    let total: Int = hours_in_all(params.hours);
    let names: String = join_with(params.people, ", ");
}

instance effort {
    system: Effort;
    params: {hours: [3, 5, 8], people: ["Ada", "Ben"]};
}
