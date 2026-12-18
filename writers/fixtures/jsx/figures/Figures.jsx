---
summary: A report's key figures and its badges, one of each tone; the figures give a number, a unit, a label and a trend, the last without a unit or a trend.
args:
  period: Text = "This week"
---
<Stack id="figures">
  <Heading id="title">Figures</Heading>
  <Paragraph id="period">{period}</Paragraph>
  <KpiRow id="kpis">
    <Kpi id="requests">
      <KpiValue id="value">1204</KpiValue>
      <KpiLabel id="label">Requests</KpiLabel>
      <KpiTrend id="trend" tone="ok">up 4 percent</KpiTrend>
    </Kpi>
    <Kpi id="latency">
      <KpiValue id="value">42</KpiValue>
      <KpiUnit id="unit">ms</KpiUnit>
      <KpiLabel id="label">Median latency</KpiLabel>
      <KpiTrend id="trend" tone="warn">up 8 ms</KpiTrend>
    </Kpi>
    <Kpi id="errors">
      <KpiValue id="value">3</KpiValue>
      <KpiLabel id="label">Errors</KpiLabel>
      <KpiTrend id="trend" tone="error">up 2</KpiTrend>
    </Kpi>
    <Kpi id="users">
      <KpiValue id="value">318</KpiValue>
      <KpiLabel id="label">Active users</KpiLabel>
    </Kpi>
  </KpiRow>
  <Inline id="badges">
    <Badge id="draft">Draft</Badge>
    <Badge id="passed" tone="ok">Passed</Badge>
    <Badge id="slow" tone="warn">Slow</Badge>
    <Badge id="failed" tone="error">Failed</Badge>
  </Inline>
</Stack>
