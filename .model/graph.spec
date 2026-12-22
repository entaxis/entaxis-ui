spec 0.3

// A state machine's graph and what an element of kind Graph draws of it
// (records/console-design.md D121 to D125). The graph has the shape of
// entaxis-studio's data (`graph` of each machine in
// schema/studio-data-1.schema.json at 781ea5e); the writer ui-web derives the
// same from a service type's machine (ServiceType.graph). Where its nodes
// and edges are drawn is no IR: the layout library ui-layout gives the
// positions (`diagram::graph_place`, writers/layout), whose JSON is held by
// writers/ui-web/runtime/positions.schema.json, since spec 0.1 has neither
// signed integers nor binary64 numbers.
package ui;

// A node of a state graph: a state, by its name, and whether it is the
// machine's initial state.
// Open: the id identifies a node among the nodes of a graph. Needs a
// rule over each list that holds the records; a rule over all instances
// of the type is another rule.
#[undeclared]
fn identity(id: Any) -> Bool;

#[seq(30)]
#[rules([
self.id != "",
identity(self.id)
])]
struct GraphNode {
    id: String;
    #[default(false)]
    initial: Bool;
}

// An edge of a state graph: the states it joins, `from` and `to`, its
// labels, `event` or `event refused R` for a refusal, each once, and the
// indices of the transitions it stands for. A graph has one edge per
// ordered pair of states a transition joins, in the order of its first
// transition, so the two edges between two states run in opposite
// directions, and an edge from a state to itself is a self-loop.
#[seq(31)]
#[rules([
self.from != "",
self.to != "",
spec01::unique(self.labels),
spec01::unique(self.transitions),
spec01::nonempty(self.transitions)
])]
struct GraphEdge {
    from: String;
    to: String;
    #[default([])]
    labels: List<String>;
    #[default([])]
    transitions: List<Natural>;
}

// A state machine's graph: its states as nodes, in declaration order, the
// initial one once, and its edges between them.
// Open: one edge per ordered pair of states, and one initial node in a
// graph with nodes. Needs a projection of two fields of each item and a
// count of the items a predicate holds for.
#[undeclared]
fn distinctEdges(edges: List<GraphEdge>) -> Bool;

#[undeclared]
fn oneInitial(nodes: List<GraphNode>) -> Bool;

#[seq(32)]
#[rules([
spec01::unique(self.nodes),
spec01::unique(map(self.nodes, |item| item.id)),
all(self.edges, |e| spec01::contains(map(self.nodes, |item| item.id), e.from) && spec01::contains(map(self.nodes, |item| item.id), e.to)),
distinctEdges(self.edges),
oneInitial(self.nodes)
])]
struct StateGraph {
    #[default([])]
    nodes: List<GraphNode>;
    #[default([])]
    edges: List<GraphEdge>;
}

// What an element of kind Graph draws and marks (records/console-design.md
// D121): `graph` binds its StateGraph, known when the page is built or live;
// `current` binds the id of the current node, a Text; `enabled` the indices
// of the transitions enabled now, a List<Natural>; `taken` the index of the
// transition the last step took, a Natural, absent before the first step;
// `maybe` the indices of the transitions whose guard cannot be decided now,
// such as one that reads the event's arguments, and `failing` those whose
// guard stopped with a run error, each a List<Natural> (D168). An index
// lies in at most one of `enabled`, `maybe` and `failing`: the writer
// refuses two that share one when it knows both, the runtime when it reads
// them. An edge takes one state, the first its transitions hold of
// `failing`, `enabled` and `maybe`, and is taken when its transitions hold
// the one taken; a mark left out marks nothing.
// `messages` are the element's texts, each filled with the machine values
// of its node or edge: `node` (placeholder `id`) the name of a node,
// `initial` (`id`) the name of the initial node, and `edge` (`from`, `to`,
// `labels`, the edge's labels joined by `, `) the name of an edge, `maybe`
// and `failing` (the same placeholders) the name of an edge in that state,
// and `layout` (`detail`) the text a graph known at run time alone shows in
// its place when the runtime cannot place it, the reason a machine value
// (D125): the layout module that did not load, a value that is no graph, a
// label without a place. `legendCurrent`, `legendEnabled`, `legendTaken`,
// `legendMaybe` and `legendFailing` are the texts of the legend's entries,
// one per mark the graph binds, which the legend lists while a node or an
// edge carries it (D168). A node shows its id.
#[seq(33)]
#[rules([
spec01::unique(self.messages),
spec01::unique(map(self.messages, |item| item.code)),
spec01::contains(map(self.messages, |item| item.code), "node") && spec01::contains(map(self.messages, |item| item.code), "initial") && spec01::contains(map(self.messages, |item| item.code), "edge"),
all(self.messages, |m| m.code == "node" || m.code == "initial" || m.code == "edge" || m.code == "maybe" || m.code == "failing" || m.code == "layout" || m.code == "legendCurrent" || m.code == "legendEnabled" || m.code == "legendTaken" || m.code == "legendMaybe" || m.code == "legendFailing")
])]
struct Diagram {
    graph: Binding;
    current: Binding?;
    enabled: Binding?;
    taken: Binding?;
    maybe: Binding?;
    failing: Binding?;
    #[default([])]
    messages: List<MessageText>;
}
