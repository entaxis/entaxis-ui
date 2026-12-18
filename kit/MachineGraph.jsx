---
summary: A state machine's graph, its states as nodes and one edge per pair of states a transition joins, drawn where the layout library places them; the current state, the transitions enabled now and the one the last step took are marked from data, and each mark may be left out, so a graph without marks shows the machine alone. nodeMessage names a node by its id, initialMessage the initial node, edgeMessage an edge by its states and its labels, and layoutMessage says why a graph known at run time alone is not drawn.
args:
  id: Text
  label: Text
  graph: ui::StateGraph
  current: Option<Text>
  enabled: Option<List<Natural>>
  taken: Option<Natural>
  nodeMessage: Text = "{id}"
  initialMessage: Text = "{id}, initial"
  edgeMessage: Text = "{from} to {to}: {labels}"
  layoutMessage: Text = "The diagram cannot be drawn: {detail}"
---
<Graph id={id} variant="kit-graph" label={label} graph={graph} current={current} enabled={enabled} taken={taken} nodeMessage={nodeMessage} initialMessage={initialMessage} edgeMessage={edgeMessage} layoutMessage={layoutMessage} />
