---
summary: Figures with their past behind them; six known when the page is built, one of them without a point, and one that the page reads from its service.
args:
  report: shop::Report
---
<Stack id="past">
  <KpiRow id="known">
    <Kpi id="load">
      <KpiValue id="value">412</KpiValue>
      <KpiLabel id="label">Requests a day</KpiLabel>
      <KpiTrend id="trend" tone="ok">up 12 percent</KpiTrend>
      <KpiLine id="line" points={report.loads}/>
    </Kpi>
    <Kpi id="gaps">
      <KpiValue id="value">96</KpiValue>
      <KpiLabel id="label">Requests with a gap</KpiLabel>
      <KpiLine id="line" points={report.gaps}/>
    </Kpi>
    <Kpi id="single">
      <KpiValue id="value">7</KpiValue>
      <KpiLabel id="label">Measured once</KpiLabel>
      <KpiLine id="line" points={report.single}/>
    </Kpi>
    <Kpi id="level">
      <KpiValue id="value">5</KpiValue>
      <KpiLabel id="label">Always the same</KpiLabel>
      <KpiLine id="line" points={report.level}/>
    </Kpi>
    <Kpi id="balance">
      <KpiValue id="value">-3.5</KpiValue>
      <KpiLabel id="label">Balance</KpiLabel>
      <KpiTrend id="trend" tone="error">below 0</KpiTrend>
      <KpiLine id="line" points={report.balance} pastMessage="Von {first} bis {last}, zwischen {lowest} und {highest}"/>
    </Kpi>
    <Kpi id="none">
      <KpiValue id="value">0</KpiValue>
      <KpiLabel id="label">Without a past</KpiLabel>
      <KpiLine id="line" points={report.none}/>
    </Kpi>
  </KpiRow>
  <Query source="visitPast" as="visits" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <KpiRow id="live">
      <Kpi id="visits">
        <KpiValue id="value">{visits.data.now}</KpiValue>
        <KpiLabel id="label">Visits</KpiLabel>
        <KpiLine id="line" points={visits.data.past}/>
      </Kpi>
    </KpiRow>
  </Query>
</Stack>
