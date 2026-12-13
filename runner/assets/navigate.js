// Element Timing is a first-presentation timestamp, not exclusive CPU time.
if (globalThis.PerformanceObserver?.supportedEntryTypes?.includes("element")) {
  const paints=new Map();
  new PerformanceObserver(list=>{
    for (const entry of list.getEntries()) if (entry.identifier && !paints.has(entry.identifier))
      paints.set(entry.identifier,Math.round(entry.startTime));
    parent.postMessage({paints:[...paints]},"*");
  }).observe({type:"element",buffered:true});
}

// The preview has an opaque origin. Only the host can switch published pages.
document.addEventListener("click", event => {
  const page = event.target.closest("a[data-page]");
  if (!page || event.defaultPrevented) return;
  event.preventDefault();
  parent.postMessage({page:page.dataset.page},"*");
});
