---
package: library-kit
summary: A number with its label and a line under it.
args:
  value: any
  label: string
  children: html
---
<li class="figure">
  <span class="v" title={sh_help(label)}>{value}</span>
  <span class="l">{label}</span>
  <If test={!(sh_text(children) == "")}>
    <span class="d">{children}</span>
  </If>
</li>
