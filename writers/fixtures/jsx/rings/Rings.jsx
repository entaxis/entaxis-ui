---
summary: Two rings and the same parts as two bars; the parts of a machine by status, counted when the page is built, and the visits of a day by result, which the page reads from its service, each part's tone given by its result.
args:
  parts: List<shop::Part>
---
<Stack id="rings">
  <RingChart id="status" label="parts">
    <RingSlice id="planned" value={count(parts.status, Planned)} tone="warn">Planned</RingSlice>
    <RingSlice id="built" value={count(parts.status, Built)} tone="ok">Built</RingSlice>
    <RingSlice id="retired" value={count(parts.status, Retired)}>Retired</RingSlice>
  </RingChart>
  <PartsBar id="statusBar" label="parts">
    <RingSlice id="planned" value={count(parts.status, Planned)} tone="warn">Planned</RingSlice>
    <RingSlice id="built" value={count(parts.status, Built)} tone="ok">Built</RingSlice>
    <RingSlice id="retired" value={count(parts.status, Retired)}>Retired</RingSlice>
  </PartsBar>
  <Query source="visitList" as="visits" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="answer">
      <RingChart id="visits" label="visits">
        <Each of={visits.data} as="v">
          <RingSlice key={v.result} id="result" value={v.visits} tone={v.result} tones="served=ok, refused=error, *=neutral">{v.result}</RingSlice>
        </Each>
      </RingChart>
      <PartsBar id="visitsBar" label="visits">
        <Each of={visits.data} as="v">
          <RingSlice key={v.result} id="result" value={v.visits} tone={v.result} tones="served=ok, refused=error, *=neutral">{v.result}</RingSlice>
        </Each>
      </PartsBar>
    </Stack>
  </Query>
</Stack>
