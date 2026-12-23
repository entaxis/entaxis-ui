---
package: library-kit
summary: A sign on a book that is new since the last visit.
args:
  site: any
  book: any
---
<If test={contains(default(site.fresh, []), book.title)}>
  <span class="star" role="img" aria-label="new since your last visit" />
</If>
