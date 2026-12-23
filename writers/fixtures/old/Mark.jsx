---
package: library-kit
summary: A short word about a book, coloured by its kind.
args:
  kind: string
  text: any
---
<span class={`mark ${kind}`}>{text}</span>
