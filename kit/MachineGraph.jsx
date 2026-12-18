---
summary: A state machine's graph, its states as nodes and one edge per pair of states a transition joins, drawn where the layout library places them; the current state, the transitions enabled now and the one the last step took are marked from data. nodeMessage names a node by its id, initialMessage the initial node, and edgeMessage an edge by its states and its labels.
args:
  id: Text
  label: Text
  graph: ui::StateGraph
  current: Text
  enabled: List<Natural>
  taken: Option<Natural>
  nodeMessage: Text = "{id}"
  initialMessage: Text = "{id}, initial"
  edgeMessage: Text = "{from} to {to}: {labels}"
---
<Graph id={id} variant="kit-graph" label={label} graph={graph} current={current} enabled={enabled} taken={taken} nodeMessage={nodeMessage} initialMessage={initialMessage} edgeMessage={edgeMessage} />
