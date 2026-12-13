part entaxis-ui-interactive;

/// The browser supplies events, transport and a handle for this instance. Binding data
/// comes from the same projection as the native tutorial. The host judges every call.
fn library_binding() -> String {
    "const policy = " + to_json(library_controls()) + ";\n" + library_runtime()
}

/// DOM operations and the same-origin transport for the checked controls.
fn library_runtime() -> String {
    js! """
        const root = document.querySelector("[data-library]");
        const borrow = root.querySelector("#borrow");
        const refresh = root.querySelector("#refresh");
        const status = root.querySelector("#status");
        const path = [root.dataset.library, borrow.id];
        let generation = 0;
        let request = "";
        let revision = 0;
        let phase = "unknown";
        let busy = false;

        function draw(next, message) {
          phase = next;
          const state = policy[phase];
          borrow.disabled = busy || !state.submit;
          refresh.disabled = busy || !state.refresh;
          status.textContent = message || state.notice;
        }

        function live(turn) {
          return turn === generation && root.isConnected &&
            root.dataset.library === path[0] && borrow.id === path[1] &&
            root.contains(borrow) && borrow.dataset.action === "borrow";
        }

        async function transport(url, data) {
          const options = { cache: "no-store", signal: AbortSignal.timeout(8000) };
          if (data) Object.assign(options, {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
          });
          return fetch(url, options);
        }

        async function run(submit) {
          const turn = generation;
          const allowed = policy[phase];
          if (busy || !live(turn) || !(submit ? allowed.submit : allowed.refresh)) return;
          const owner = submit ? borrow : refresh;
          const restoreFocus = document.activeElement === owner;
          busy = true;
          if (submit) request = crypto.randomUUID();
          draw(submit ? "pending" : "unknown", submit ? "" : "Checking availability…");
          try {
            if (submit) {
              try {
                await transport("/borrow", { book: path[0], revision, request });
              } catch {
                // A missing acknowledgement says nothing about a commit. Check the receipt.
              }
            }
            if (!live(turn)) return;
            const key = request;
            const reply = await transport(key ? "/receipts/" + encodeURIComponent(key) : "/offer");
            if (!reply.ok) throw new Error("Offer unavailable");
            const data = await reply.json();
            if (!live(turn) || request !== key) return;
            const offer = key ? data.offer : data;
            if ((key && typeof data.committed !== "boolean") ||
                offer.book !== path[0] || offer.action !== "borrow" ||
                !Number.isSafeInteger(offer.revision) || offer.revision < revision ||
                typeof offer.label !== "string" || !offer.label.trim() ||
                typeof offer.message !== "string" ||
                !["available", "unavailable"].includes(offer.available) ||
                offer.enabled !== (offer.available === "available") ||
                (key && data.committed && offer.enabled)) throw new Error("Invalid offer");
            revision = offer.revision;
            request = "";
            borrow.textContent = offer.label;
            busy = false;
            draw(offer.available, offer.message);
          } catch {
            if (!live(turn)) return;
            busy = false;
            draw("unknown");
          } finally {
            if (restoreFocus && live(turn) && document.activeElement === document.body) {
              (owner.disabled ? refresh : owner).focus();
            }
          }
        }

        borrow.addEventListener("click", () => run(true));
        refresh.addEventListener("click", () => run(false));
        window.addEventListener("pagehide", () => {
          generation++;
          busy = false;
          root.querySelector("#draft").value = "";
          draw("unknown");
        });
        window.addEventListener("pageshow", event => { if (event.persisted) run(false); });
        run(false);
    """
}
