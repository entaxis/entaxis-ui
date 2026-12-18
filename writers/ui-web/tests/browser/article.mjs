// Test data, never part of a page: the Article's state graph as the service view derives it
// (writers/fixtures/jsx/machine), which the live graph's simulation answers in livegraph.spec.mjs
// and site.spec.mjs.

/** The Article's graph: five states, a self-loop, two parallel edges and an edge of two labels. */
export const ARTICLE = {
  nodes: [
    {id: "Draft", initial: true},
    {id: "Review", initial: false},
    {id: "Approved", initial: false},
    {id: "Published", initial: false},
    {id: "Archived", initial: false},
  ],
  edges: [
    {from: "Draft", to: "Review", labels: ["submit"], transitions: [0]},
    {from: "Review", to: "Draft", labels: ["revise"], transitions: [1]},
    {from: "Review", to: "Review", labels: ["comment"], transitions: [2]},
    {from: "Review", to: "Approved", labels: ["approve"], transitions: [3]},
    {from: "Approved", to: "Published", labels: ["publish"], transitions: [4]},
    {from: "Published", to: "Archived", labels: ["archive", "retire"], transitions: [5, 6]},
  ],
}
