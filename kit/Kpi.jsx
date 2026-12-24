---
summary: One key figure of a KpiRow, its KpiValue and optional KpiUnit on one line, then its KpiLabel, an optional KpiTrend and an optional KpiLine, its past behind the number.
args:
  id: Text
  children: html
---
<Row id={id} role="group" variant="kit-kpi">{children}</Row>
