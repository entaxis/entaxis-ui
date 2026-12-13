part entaxis-ui-http-web;

/// Bind the catalog's session function. Keep failures on the requesting screen and
/// discard the entire session on a challenge, including an expired query response.
fn http_app_binding() -> String {
    js! """
        if (app.app !== policy.app || app.placement !== policy.placement ||
            app.transport.credentials !== 'include' || (app.transport.base || '') !== policy.transport.base ||
            app.transport.signed_out !== policy.transport.signed_out) {
          throw new Error('Application and transport disagree. Reload the page.');
        }
        const signedOut = app.screens.find(s => s.id === policy.transport.signed_out);
        if (!signedOut) throw new Error('Missing signed-out screen');
        const routes = new Map(policy.routes.map(route => [route.name, route]));
        const empty = {steps: [], state: {}, measures: {}, answers: []};
        let gone = false;
        let opening = policy.opening;
        let active = false;
        let pending = null;

        function leave() {
          gone = true;
          S.steps = [];
          S.records = [];
          S.sent = 0;
          S.picks = {};
          S.open = {};
          S.made = 0;
          S.last = null;
          log.length = 0;
          window.appSession = empty;
          root.replaceChildren();
          // A query may expire after the renderer selected a screen for this draw.
          // Convert that selection too, before handing control back to the renderer.
          for (const screen of app.screens) Object.assign(screen, signedOut);
          app.screens = [signedOut];
          app.navigation = [];
        }

        function failure(name, reason) {
          return {do: name, accepted: false, refused: {refused: reason}};
        }

        function address(route, input) {
          const used = new Set(route.body);
          const parts = route.path.split('/').map(segment => {
            if (!segment.startsWith('{')) return segment;
            const key = segment.slice(1, -1);
            const value = input[key];
            if (!Object.hasOwn(input, key) ||
                !(typeof value === 'string' || Number.isFinite(value)) ||
                !String(value).trim() || ['.', '..'].includes(String(value)) ||
                /[\\/%?#\u0000-\u001f\u007f]/.test(String(value))) {
              throw new Error('Invalid path input');
            }
            used.add(key);
            return encodeURIComponent(value);
          });
          if (Object.keys(input).some(k => !used.has(k))) throw new Error('Unexpected input');
          if (parts[1] === '.entaxis') throw new Error('Reserved endpoint');
          return policy.transport.base + parts.join('/');
        }

        async function request(name, input, method) {
          const route = routes.get(name);
          if (!route || route.method !== method) return failure(name, 'unsupported binding');
          let url;
          try {
            url = address(route, input);
          } catch {
            return failure(name, 'invalid request inputs');
          }
          const options = {
            method, credentials: 'include', cache: 'no-store', redirect: 'error',
            signal: AbortSignal.timeout(30000)
          };
          if (method === 'POST') {
            options.headers = {'content-type': 'application/json'};
            options.body = JSON.stringify(Object.fromEntries(route.body
              .filter(k => Object.hasOwn(input, k)).map(k => [k, input[k]])));
          }
          let response;
          try {
            response = await fetch(url, options);
          } catch {
            return failure(name, method === 'POST' ? 'outcome unknown, refresh before retrying' : 'query unavailable');
          }
          if (response.status === 401) {
            leave();
            return failure(name, 'signed out');
          }
          let value;
          try {
            value = await response.json();
          } catch {
            return failure(name, response.ok ? 'invalid JSON reply' : 'HTTP ' + response.status);
          }
          if (!response.ok) {
            const reason = value && (value.reason || value.refused || value.error);
            return failure(name, typeof reason === 'string' ? reason : 'HTTP ' + response.status);
          }
          return {do: name, accepted: true, answer: value};
        }

        // Calls are serialized by the renderer. Keep an in-flight button from being
        // queued twice. An explicit refresh asks for the screen without replaying a step.
        root.addEventListener('click', event => {
          const link = event.target.closest('a');
          const refresh = policy.refresh && link && link.dataset.element === policy.refresh &&
            link.origin === location.origin && link.pathname === location.pathname &&
            link.hash === location.hash;
          const command = event.target.closest('button[data-element]');
          if ((command || refresh || event.target.closest('nav a')) &&
              (active || S.steps.length > S.sent || (command && gone))) {
            event.preventDefault();
            event.stopImmediatePropagation();
          } else if (refresh && !gone && !event.ctrlKey && !event.metaKey &&
                     !event.shiftKey && !event.altKey) {
            event.preventDefault();
            redraw();
          }
        }, true);

        session = async asks => {
          if (gone) return empty;
          active = true;
          try {
            if (opening) {
              const name = opening;
              opening = '';
              const opened = await request(name, {}, 'POST');
              if (gone) return empty;
              if (!opened.accepted) pending = opened;
            }
            if (pending) return {error: pending.do + ': ' + pending.refused.refused};
            if (!asks.length) {
              // Keep a refusal on the draw that submitted it. A later refresh or a
              // different screen must not display a stale reason for a new request.
              S.records = [];
              while (S.sent < S.steps.length) {
                // Consume before issuing the request. A lost response never retries a write.
                const step = S.steps[S.sent++];
                const record = (step.then || []).length
                  ? failure(step.do, 'unsupported chained operation')
                  : await request(step.do, step.input, 'POST');
                if (gone) return empty;
                S.records.push({records: [record]});
              }
            }
            const answers = [];
            const unique = new Map();
            for (const ask of asks) {
              const key = JSON.stringify([ask.do, ask.input]);
              if (!unique.has(key)) unique.set(key, await request(ask.do, ask.input, 'GET'));
              if (gone) return empty;
              answers.push(unique.get(key));
            }
            const denied = answers.filter(a => !a.accepted);
            const steps = S.records.slice();
            if (denied.length) {
              const last = steps[steps.length - 1];
              const refused = last ? last.records.filter(r => !r.accepted) : [];
              steps.push({records: refused.concat(denied)});
            }
            return {steps, state: {}, measures: {}, answers};
          } finally {
            active = false;
          }
        };
    """
}
