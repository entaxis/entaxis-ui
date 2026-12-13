// The session host attaches credentials. This binding holds only the visible revision.
(() => {
  const form = document.querySelector("#editor");
  const input = form.querySelector("#handle");
  const submit = form.querySelector("#submit");
  const refresh = form.querySelector("#refresh");
  const message = form.querySelector("#message");
  let revision = 0;
  let active;
  const disable = () => { input.disabled = submit.disabled = true; };
  const request = (options = {}) => fetch("/profile", {
    mode: "same-origin", credentials: "omit", redirect: "error", cache: "no-store", ...options,
  });

  async function update(save) {
    if (active || (save && submit.disabled)) return;
    const controller = new AbortController();
    active = controller;
    const {signal} = controller;
    refresh.disabled = true;
    disable();
    try {
      let feedback;
      if (save) {
        const response = await request({
          signal, method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ value: input.value, revision }),
        });
        if (signal.aborted) return;
        if (response.status === 422) feedback = "Check the format of your handle.";
        else if (response.status === 409) feedback = "The profile changed. Review the current value.";
        else if (response.status !== 202) throw new Error();
      }
      const response = await request({signal});
      if (!response.ok) throw new Error();
      const data = await response.json();
      if (signal.aborted) return;
      if (typeof data.value !== "string" || typeof data.message !== "string" ||
          typeof data.enabled !== "boolean" || !Number.isSafeInteger(data.revision) ||
          data.revision < revision) throw new Error();
      revision = data.revision;
      input.value = data.value;
      input.disabled = submit.disabled = !data.enabled;
      message.textContent = feedback || data.message;
    } catch {
      if (signal.aborted) return;
      input.value = "";
      message.textContent = "Cannot read this profile. Check your session and refresh.";
    } finally {
      if (active === controller) {
        active = undefined;
        refresh.disabled = false;
      }
    }
  }

  form.addEventListener("submit", event => { event.preventDefault(); update(true); });
  refresh.addEventListener("click", () => update(false));
  window.addEventListener("pagehide", () => {
    active?.abort();
    active = undefined;
    revision = 0;
    disable();
    refresh.disabled = true;
    input.value = message.textContent = "";
  });
  if (location.protocol === "https:" || location.protocol === "http:") {
    window.addEventListener("pageshow", () => update(false));
  }
})();
