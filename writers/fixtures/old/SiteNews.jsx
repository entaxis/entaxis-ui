---
package: library-kit
summary: The day the page last changed, or nothing when the site does not say.
args:
  site: any
  current: string
---
<If test={!(type_of(default(site.changed, null)) != "map" || type_of(default(site.changed[current], null)) != "map")}>
  <p class="news">
    {"Changed on "}
    <b>
      <time datetime={site.changed[current].day}>{slice(site.changed[current].day, 0, 10)}</time>
    </b>
    {" by "}
    <code>{site.changed[current].by}</code>
    <If test={len(default(site.changed.any, [])) > 0}>
      {" with "}
      <span class="dot" aria-hidden="true" />
      {" other pages"}
    </If>
  </p>
</If>
