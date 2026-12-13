// The preview has an opaque origin. Only the host can switch published pages.
document.addEventListener("click", event => {
  const page = event.target.closest("a[data-page]");
  if (!page || event.defaultPrevented) return;
  event.preventDefault();
  parent.postMessage({page:page.dataset.page},"*");
});
