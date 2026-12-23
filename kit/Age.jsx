---
summary: How long something took, from since to until; without an until how long it has run, which counts on every second while the page is open. Each time is milliseconds since 1970 in UTC. asOf is the time of the answer that holds since, by the clock of its service; without it the clock of the page counts. Without a since it is empty.
args:
  id: Text
  since: Option<Natural>
  until: Option<Natural>
  asOf: Option<Natural>
---
<Time id={id} variant="kit-age" since={since} until={until} asOf={asOf}/>
