---
summary: A measured value within its known range, such as the share of a quota used, named by its label; the body is its text for a reader without the gauge. low and high bound the low and the high part of the range and optimum is the best value; each may be left out.
args:
  id: Text
  label: Text
  value: Natural
  min: Natural
  max: Natural
  low: Option<Natural>
  high: Option<Natural>
  optimum: Option<Natural>
  children: html
---
<Text id={id} role="meter" label={label} value={value} min={min} max={max} low={low} high={high} optimum={optimum}>{children}</Text>
