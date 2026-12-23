      // Each step and each query of the page goes to the route that `policy` names for it. The page
      // holds no credential and no session.
      if (app.app !== policy.app || app.placement !== policy.placement ||
          app.transport.credentials !== 'none' || (app.transport.base || '') !== policy.base) {
        throw new Error('Application and transport disagree. Reload the page.');
      }
      const routes = new Map(policy.routes.map((route) => [route.name, route]));
      let opening = policy.opening;
      let active = false;
      let unopened = null;
      document.body.dataset.routes = policy.digest;

      const failure = (name, reason) => ({ do: name, accepted: false, refused: { refused: reason } });

      const address = (route, input) => {
        const used = new Set(Object.keys(route.body));
        const parts = route.path.split('/').map((segment) => {
          if (!segment.startsWith('{')) return segment;
          const key = segment.slice(4, -1);
          const value = Object.hasOwn(input, key) ? input[key] : null;
          if (!(typeof value === 'string' || Number.isFinite(value)) || !String(value).trim() ||
              ['.', '..'].includes(String(value)) || /[\\/%?#\u0000-\u001f\u007f]/.test(String(value))) {
            throw new Error('Invalid path input');
          }
          used.add(key);
          return encodeURIComponent(value);
        });
        if (Object.keys(input).some((key) => !used.has(key))) throw new Error('Unexpected input');
        return policy.base + parts.join('/');
      };

      const request = async (name, input, method) => {
        const route = routes.get(name);
        if (!route || route.method !== method) return failure(name, 'unsupported binding');
        const options = {
          method, credentials: 'omit', cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(30000),
        };
        let url;
        try {
          url = address(route, input);
        } catch {
          return failure(name, 'invalid request inputs');
        }
        if (method === 'POST') {
          options.headers = { 'content-type': 'application/json' };
          options.body = JSON.stringify(Object.fromEntries(Object.entries(route.body)
            .filter(([key]) => Object.hasOwn(input, key)).map(([key, member]) => [member, input[key]])));
        }
        let response;
        try {
          response = await fetch(url, options);
        } catch {
          return failure(name, method === 'POST' ? 'outcome unknown, refresh before retrying' : 'query unavailable');
        }
        let value;
        try {
          value = await response.json();
        } catch {
          return failure(name, response.ok ? 'invalid JSON reply' : 'HTTP ' + response.status);
        }
        if (response.ok) return { do: name, accepted: true, answer: value };
        // Only a short reason is shown. Other text of an error may hold data of the request.
        const reason = value && value.reason;
        const short = typeof reason === 'string' && /^[a-z][a-z0-9_-]{0,62}$/.test(reason);
        return failure(name, short ? reason : 'HTTP ' + response.status);
      };

      // A refresh keeps what the person has typed, for the same screen only.
      const refreshScreen = async () => {
        const screen = document.body.dataset.screen;
        const controls = () => Array.from(root.querySelectorAll('input[name], select[name]'));
        const draft = controls().map((field) => ({ name: field.name, value: field.value, checked: field.checked }));
        await draw();
        if (screen !== document.body.dataset.screen) return;
        controls().forEach((field, i) => {
          if (!draft[i] || draft[i].name !== field.name) return;
          if (field.type === 'checkbox') field.checked = draft[i].checked;
          else if (!field.options || Array.from(field.options).some((o) => o.value === draft[i].value)) {
            field.value = draft[i].value;
          }
        });
      };

      // A button pressed while a request runs is not queued a second time.
      root.addEventListener('click', (event) => {
        const link = event.target.closest('a');
        const refresh = policy.refresh && link && link.dataset.element === policy.refresh &&
          link.origin === location.origin && link.pathname === location.pathname && link.hash === location.hash;
        if ((event.target.closest('button[data-element]') || refresh || event.target.closest('nav a')) &&
            (active || S.steps.length > S.sent)) {
          event.preventDefault();
          event.stopImmediatePropagation();
        } else if (refresh && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
          event.preventDefault();
          refreshScreen().catch(() => { status.textContent = 'Could not refresh'; });
        }
      }, true);

      session = async (asks) => {
        active = true;
        try {
          if (opening) {
            const name = opening;
            opening = '';
            const opened = await request(name, {}, 'POST');
            if (!opened.accepted) unopened = opened;
          }
          if (unopened) return { error: unopened.do + ': ' + unopened.refused.refused };
          if (!asks.length) {
            // A refusal stays on the draw that sent its step.
            S.records = [];
            delete root.dataset.unavailable;
            while (S.sent < S.steps.length) {
              // A step counts as sent before its request: a lost answer never sends it again.
              const step = S.steps[S.sent++];
              const record = await request(step.do, step.input, 'POST');
              S.records.push({ records: [record] });
            }
          }
          const answers = [];
          const asked = new Map();
          for (const ask of asks) {
            const key = JSON.stringify([ask.do, ask.input]);
            if (!asked.has(key)) asked.set(key, await request(ask.do, ask.input, 'GET'));
            answers.push(asked.get(key));
          }
          const denied = [...asked.values()].filter((a) => !a.accepted);
          const steps = S.records.slice();
          if (denied.length) {
            root.dataset.unavailable = [...new Set(denied.map((a) => a.do))].join(' ');
            const last = steps[steps.length - 1];
            const refused = last ? last.records.filter((r) => !r.accepted) : [];
            const notices = last && last.records.some((r) => r.accepted)
              ? denied.map((a) => failure(a.do, 'Update accepted. Could not read ' + a.do + ' (' + a.refused.refused + ').'))
              : denied;
            steps.push({ records: refused.concat(notices) });
          }
          return { steps, state: {}, measures: {}, answers };
        } finally {
          active = false;
        }
      };
