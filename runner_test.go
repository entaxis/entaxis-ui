package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

const failingSuite = `/// An intentional failure for the developer tool.
package counter;
layer world;

/// One press of a button.
domain counting;

/// Count clicks.
#[domain(counting)]
system Counter {
    state {
        clicks: Int = 0;
    }
    measure actions = state.clicks;
    operation press() {
        update { clicks: state.clicks + 1 }
    }
    /// Two clicks would be required.
    scenario needs-two {
        step press();
        expect { state.clicks == 2; }
    }
    /// One click suffices.
    scenario one {
        step press();
        expect { state.clicks == 1; }
    }
}`

func TestScenarioRunner(t *testing.T) {
	ui := driver(t)
	base := t.TempDir()
	// Launch outside examples/ so the folder cannot implicitly supply layer world.
	form := filepath.Join(base, "form")
	if err := os.CopyFS(form, os.DirFS("examples/form")); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(base, "private form")
	systems(t, "fmt", "--check", "runner", "spec/entaxis-ui-surface.spec", "spec/entaxis-ui-forms.spec", "fixtures/navigation.spec", "fixtures/fields.spec")
	systems(t, "-w", "spec", "-w", "fixtures/fields.spec", "--closure", "form-fixtures", "test", "--full")
	systems(t, "-w", "spec/entaxis-ui-surface.spec", "-w", "fixtures/navigation.spec", "test", "--full")
	systems(t, "-w", "spec/entaxis-ui-surface.spec", "-w", "fixtures/navigation.spec", "check-model", "navigation-fixtures/Drawer", "--no-reduce")
	systems(t, "-w", "runner", "-w", "spec/entaxis-ui-surface.spec", "-w", filepath.Join(testRelease(t), "systems/specs"), "--closure", "entaxis-ui-edits", "--closure", "entaxis-ui-spacing", "--closure", "entaxis-ui-journeys", "test", "--under", "runner")
	systems(t, "-w", "runner/entaxis-ui-observations.spec", "test", "--full")
	systems(t, "-w", "runner/static", "test", "--full")
	systems(t, "-w", "runner/entaxis-ui-history.spec", "test", "--full")
	systems(t, "-w", "runner/entaxis-ui-evolve.spec", "test", "--system", "entaxis-ui-evolve/Search")
	systems(t, "-w", "runner", "-w", "spec/entaxis-ui-surface.spec", "-w", "targets/web/entaxis-ui-code-web.spec", "-w", "targets/web/entaxis-ui-surface-web.spec", "-w", filepath.Join(testRelease(t), "systems/specs"), "--closure", "entaxis-ui-runner", "test", "--under", "runner")
	ui(true, "test", form, "--ui", "--no-open", "--out", out)
	index := read(t, filepath.Join(out, "index.html"))
	project := read(t, filepath.Join(out, "project.js"))
	for _, expect := range []string{"entaxis-ui-form/ProfileForm", "save", "refuse", "retry"} {
		if !strings.Contains(index, expect) {
			t.Fatalf("missing %s", expect)
		}
	}
	if strings.Contains(index, "package entaxis-ui-form") || strings.Contains(index, "src=\"project.js\"") ||
		strings.Contains(project, "entaxis-ui-form-site") || !strings.Contains(project, "package entaxis-ui-form;") {
		t.Fatal("project material leaked or missing")
	}
	if info, e := os.Stat(out); e != nil || info.Mode().Perm()&0077 != 0 {
		t.Fatal("unprotected runner output")
	}
	ui(false, "test", form, "--ui", "--no-open", "--scenario", "absent", "--out", out)
	ui(false, "test", form, "--ui", "--param", "x=1", "--out", out)
	ui(false, "build", form, "--out", out)
	ui(false, "build", form, "--ui")
	app := filepath.Join(base, "ordinary")
	ui(true, "build", form, "--out", app)
	ui(false, "test", form, "--ui", "--no-open", "--out", app)
	if _, err := os.Stat(filepath.Join(app, "project.js")); !os.IsNotExist(err) {
		t.Fatal("runner in application")
	}
	ui(true, "test", form, "--ui", "--no-open", "--out", out)
	starter := filepath.Join(base, "starter")
	ui(true, "init", starter)
	entry := strings.TrimSpace(ui(true, "test", starter, "--ui", "--no-open"))
	if !strings.Contains(read(t, entry), "entaxis-ui-starter/Site") {
		t.Fatal("no starter runner")
	}
	plain := filepath.Join(base, "single")
	if err := os.Mkdir(plain, 0700); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(plain, "counter.spec"), []byte(failingSuite), 0600); err != nil {
		t.Fatal(err)
	}
	failed := strings.TrimSpace(ui(true, "test", plain, "--ui", "--no-open", "--scenario", "needs-two"))
	if !strings.Contains(read(t, failed), "counter/Counter") {
		t.Fatal("no standalone runner")
	}
	if os.Getenv("UI_BROWSER") == "1" {
		proof := os.Getenv("UI_ARTIFACTS")
		if proof == "" {
			proof = base
		}
		fixtureTool(t, "node", "runner/interaction-test.mjs", testRelease(t), t.TempDir())
		fixtureTool(t, "node", "runner/observation-test.mjs")
		fixtureTool(t, "node", "targets/web/navigation-test.mjs", testRelease(t))
		fixtureTool(t, "node", "runner/proposal-test.mjs")
		fixtureTool(t, "node", "runner/replay-test.mjs", testRelease(t), starter)
		inline := fixtureTool(t, "node", "runner/inline-test.mjs", testRelease(t), t.TempDir())
		static := fixtureTool(t, "node", "runner/static-test.mjs", t.TempDir())
		fixtureTool(t, "node", "runner/review.mjs", out, filepath.Join(proof, "runner-proof"),
			filepath.Dir(failed), filepath.Dir(entry), os.Getenv("UI_CLI"), testRelease(t), starter,
			strings.TrimSpace(string(inline)), strings.TrimSpace(string(static)))
	}
	if err := os.WriteFile(filepath.Join(out, "project.js"), []byte("edited"), 0600); err != nil {
		t.Fatal(err)
	}
	ui(false, "test", form, "--ui", "--no-open", "--out", out)
	if read(t, filepath.Join(out, "project.js")) != "edited" {
		t.Fatal("overwrote changed sources")
	}
}
