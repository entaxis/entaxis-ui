---
summary: What a program that Spec serves computes, each gauge with its last value and the readings behind it, the share of each in the sum, and the readings of one gauge by its name; the program answers no shares where it cannot divide.
---
<Stack id="gauges">
  <Query source="stationRead" id="meters::station" as="station" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="read">
      <KpiRow id="figures">
        <Each of={station.data.gauges} as="gauge" keyBy="index">
          <Kpi id="gauge">
            <KpiValue id="value">{gauge.value}</KpiValue>
            <KpiLabel id="label">{gauge.name}</KpiLabel>
            <KpiLine id="line" points={gauge.points}/>
          </Kpi>
        </Each>
      </KpiRow>
      <Meter id="mean" label="Mean" value={station.data.mean} min={0} max={10}>{station.data.mean} of 10</Meter>
      <Age id="age" since={station.data.begun}/>
      <DataTable id="shares" emptyMessage="No gauge yet">
        <TableRow id="head">
          <SortHeader id="name">Gauge</SortHeader>
          <SortHeader id="percent">Share</SortHeader>
        </TableRow>
        <Each of={station.data.shares} as="share" keyBy="index">
          <TableRow id="share">
            <TableCell id="name">{share.name}</TableCell>
            <FigureCell id="percent" number={share.percent} unit="%"/>
          </TableRow>
        </Each>
      </DataTable>
      <RankedBars id="bars" label="Shares, the largest first">
        <Each of={station.data.shares} as="share" keyBy="index">
          <RankedBar id="bar" value={share.percent}>{share.name}</RankedBar>
        </Each>
      </RankedBars>
      <RingChart id="ring" label="percent">
        <Each of={station.data.shares} as="share" keyBy="index">
          <RingSlice id="slice" value={share.percent}>{share.name}</RingSlice>
        </Each>
      </RingChart>
      <KpiRow id="entry">
        <Kpi id="north">
          <KpiValue id="value">{count(station.data.readings.north)}</KpiValue>
          <KpiLabel id="label">readings of north, one gauge of {count(station.data.readings)}</KpiLabel>
          <KpiLine id="line" points={station.data.readings.north}/>
        </Kpi>
      </KpiRow>
    </Stack>
  </Query>
</Stack>
