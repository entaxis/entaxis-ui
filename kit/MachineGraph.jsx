---
summary: A state machine's graph, its states as nodes and one edge per pair of states a transition joins, drawn where the layout library places them; the current state, the transitions enabled now, the one the last step took, those whose guard cannot be decided now and those whose guard stopped with an error are marked from data, and each mark may be left out, so a graph without marks shows the machine alone. Under the drawing a legend lists the marks a node or an edge carries. nodeMessage names a node by its id, initialMessage the initial node, edgeMessage an edge by its states and its labels, maybeMessage and failingMessage an edge whose guard is undecided or failed, the legend messages the legend's entries, and layoutMessage says why a graph known at run time alone is not drawn.
args:
  id: Text
  label: Text
  graph: ui::StateGraph
  current: Option<Text>
  enabled: Option<List<Natural>>
  taken: Option<Natural>
  maybe: Option<List<Natural>>
  failing: Option<List<Natural>>
  nodeMessage: Text = "{id}"
  initialMessage: Text = "{id}, initial"
  edgeMessage: Text = "{from} to {to}: {labels}"
  maybeMessage: Text = "{from} to {to}: {labels}, may be enabled"
  failingMessage: Text = "{from} to {to}: {labels}, guard failed"
  layoutMessage: Text = "The diagram cannot be drawn: {detail}"
  legendCurrentMessage: Text = "current state"
  legendEnabledMessage: Text = "enabled"
  legendTakenMessage: Text = "last step"
  legendMaybeMessage: Text = "may be enabled"
  legendFailingMessage: Text = "guard failed"
---
<Graph id={id} variant="kit-graph" label={label} graph={graph} current={current} enabled={enabled} taken={taken} maybe={maybe} failing={failing} nodeMessage={nodeMessage} initialMessage={initialMessage} edgeMessage={edgeMessage} maybeMessage={maybeMessage} failingMessage={failingMessage} layoutMessage={layoutMessage} legendCurrentMessage={legendCurrentMessage} legendEnabledMessage={legendEnabledMessage} legendTakenMessage={legendTakenMessage} legendMaybeMessage={legendMaybeMessage} legendFailingMessage={legendFailingMessage} />
