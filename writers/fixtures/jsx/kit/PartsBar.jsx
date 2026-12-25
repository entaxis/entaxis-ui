---
summary: Label and value pairs as the parts of one bar, each as long as its value's share of the sum of the values; below it the sum before the label, what the parts are parts of, and the parts beside one another, each its label and value, which is what an assistive technology reads. Its children are RingSlice components, as those of a RingChart, which shows the same parts as a ring.
args:
  id: Text
  label: Text
  children: html
---
<Strip id={id} label={label} variant="kit-parts-bar">{children}</Strip>
