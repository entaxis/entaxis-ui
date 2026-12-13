package main

import (
	"bytes"
	"encoding/json"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
)

// Keep release logs and browser profiles out of the source tree. Only browser
// fixtures need access to installed Node packages and the Chromium cache.
func fixtureTool(t *testing.T, name string, args ...string) []byte {
	t.Helper()
	tmp := t.TempDir()
	cmd := exec.Command(name, args...)
	cmd.Env = []string{"PATH=", "HOME=" + tmp, "TMPDIR=" + tmp, "ENTAXIS_RUN_HOME=" + tmp}
	if name == "node" {
		browsers := os.Getenv("PLAYWRIGHT_BROWSERS_PATH")
		if browsers == "" {
			cache, err := os.UserCacheDir()
			if err != nil {
				t.Fatal(err)
			}
			browsers = filepath.Join(cache, "ms-playwright")
		}
		cmd.Env = append(cmd.Env, "PLAYWRIGHT_BROWSERS_PATH="+browsers, "NODE_PATH="+os.Getenv("NODE_PATH"))
	}
	var stderr bytes.Buffer
	cmd.Stderr = &stderr
	data, err := cmd.Output()
	if err != nil {
		t.Fatalf("%s %q: %v\n%s\n%s", name, args, err, data, stderr.String())
	}
	if name == "node" {
		t.Logf("%s", data)
	}
	return data
}

func systems(t *testing.T, args ...string) []byte {
	t.Helper()
	return fixtureTool(t, filepath.Join(testRelease(t), "bin", "entaxis-systems"), args...)
}

func TestAuthoring(t *testing.T) {
	catalog := filepath.Join(testRelease(t), "systems", "specs")
	fixtures, err := filepath.Glob("fixtures/author*.spec")
	if err != nil {
		t.Fatal(err)
	}
	format := []string{"fmt", "--check", "0-spec/entaxis-ui-author.spec", "0-spec/entaxis-ui-author",
		"0-spec/entaxis-ui-jsx.spec", "fixtures/entaxis-ui-chapter-jsx.spec", "0-spec/entaxis-ui-fitting.spec",
		"1-kit/entaxis-ui-kit.spec", "1-kit/entaxis-ui-kit", "targets/web/entaxis-ui-kit-web.spec", "fixtures/kit.spec"}
	systems(t, append(format, fixtures...)...)

	for _, world := range [][]string{
		{"-w", "0-spec", "-w", "fixtures/author.spec", "--closure", "entaxis-ui-author-tests"},
		{"-w", "0-spec", "-w", "fixtures/entaxis-ui-chapter-jsx.spec", "-w", "fixtures/author-chapter.spec", "-w", "targets/web", "-w", "2-headless",
			"-w", catalog, "--closure", "author-chapter"},
	} {
		systems(t, append(world, "check")...)
		systems(t, append(world, "test")...)
	}
	systems(t, "-w", "0-spec", "-w", "1-kit", "-w", "targets/web/entaxis-ui-kit-web.spec", "-w", "fixtures/kit.spec",
		"--closure", "entaxis-ui-kit-tests", "test", "--under", "fixtures")
	systems(t, "-w", "0-spec", "--closure", "entaxis-ui-fitting", "test", "--system", "entaxis-ui-fitting/Fit")
}

func TestPlaygroundRuntime(t *testing.T) {
	dir := t.TempDir()
	if err := os.Mkdir(filepath.Join(dir, "runtime"), 0755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, "runtime", "entaxis_systems.wasm.gz"), []byte("damaged"), 0644); err != nil {
		t.Fatal(err)
	}
	out := make(map[string]json.RawMessage)
	work := t.TempDir()
	if err := os.CopyFS(filepath.Join(work, "sdk"), library); err != nil {
		t.Fatal(err)
	}
	if err := runtimeFiles(testRelease(t), work, dir, nil, nil, out); err == nil || len(out) > 0 {
		t.Fatal("accepted a damaged runtime")
	}
	if err := runtimeFiles(testRelease(t), work, "website", nil, nil, out); err != nil {
		t.Fatal(err)
	}
	runtime := out["playground-runtime.js"]
	if !bytes.Contains(runtime, []byte("entaxis-ui-starter.spec")) ||
		!bytes.Contains(runtime, []byte("entaxis-ui-output.spec")) ||
		bytes.Contains(runtime, []byte("entaxis-ui-fitting")) || bytes.Contains(runtime, []byte("entaxis-ui-form-site")) {
		t.Fatal("unexpected browser compiler inputs")
	}
}

func TestSite(t *testing.T) {
	root := testRelease(t)
	out := os.Getenv("UI_ARTIFACTS")
	if out == "" {
		out = t.TempDir()
	}
	ui := driver(t)
	site := filepath.Join(out, "site")
	ui(true, "build", "website", "--out", site)
	catalog := filepath.Join(root, "systems", "specs")
	world := []string{"-w", "0-spec", "-w", "1-kit", "-w", "2-web", "-w", "website", "-w", "targets/web",
		"-w", filepath.Join(catalog, "std/html.spec"),
		"-w", filepath.Join(catalog, "pillars/information.spec"),
		"-w", filepath.Join(catalog, "pillars/logic.spec"), "--closure", "entaxis-ui-site"}
	systems(t, append(world, "check")...)
	systems(t, "fmt", "--check", "website", "examples/form", "3-web", "targets/web/entaxis-ui-styles.spec",
		"2-web/entaxis-ui-document.spec", "2-web/entaxis-ui-document", "2-web/entaxis-ui-code-web.spec")
	systems(t, append(world, "test", "--under", "2-web", "--under", "targets/web")...)
	systems(t, append(world, "test", "--under", "website")...)
	ui(true, "test", "website")
	t.Run("Gallery", func(t *testing.T) {
		// Copy each published call into a fresh Index. Website-only links and
		// accidental dependencies on siblings must fail here.
		data := systems(t, append(world, "query", "package entaxis-ui-site | select gallery_examples()", "--lines")...)
		var calls []string
		if err := json.Unmarshal(data, &calls); err != nil || len(calls) == 0 {
			t.Fatalf("cannot read gallery examples: %v", err)
		}
		for _, call := range calls {
			name, _, _ := strings.Cut(strings.TrimPrefix(call, "<"), " ")
			t.Run(name, func(t *testing.T) {
				app := t.TempDir()
				source := "/// One example.\npackage app;\nuse entaxis-ui-kit;\n\n" +
					"/// Example page.\ncomponent Index() {\n    " + strings.ReplaceAll(call, "\n", "\n    ") + "\n}\n"
				if err := os.WriteFile(filepath.Join(app, "index.spec"), []byte(source), 0644); err != nil {
					t.Fatal(err)
				}
				driver(t)(true, "render", app)
			})
		}
	})

	ui(true, "build", "examples/form", "--out", filepath.Join(out, "form"))
	form := []string{"-w", "examples/form/entaxis-ui-form.spec", "--closure", "entaxis-ui-form"}
	systems(t, append(form, "test")...)
	report := systems(t, append(form, "check-model", "entaxis-ui-form/ProfileForm")...)
	var model struct{ OK bool }
	if json.Unmarshal(report, &model) != nil || !model.OK {
		t.Fatalf("form model failed: %s", report)
	}
	if err := os.WriteFile(filepath.Join(out, "form-model.json"), report, 0644); err != nil {
		t.Fatal(err)
	}

	t.Run("Browser", func(t *testing.T) {
		if os.Getenv("UI_BROWSER") != "1" {
			t.Skip("set UI_BROWSER=1 to run Chromium checks")
		}
		fixtureTool(t, "node", "examples/form/verify.mjs", filepath.Join(root, "bin", "entaxis-realize"), out)
		app := t.TempDir()
		ui(true, "init", app)
		ui(true, "build", app, "--out", filepath.Join(out, "starter"))
		if err := os.WriteFile(filepath.Join(out, "starter.json"), []byte(ui(true, "tree", app)), 0644); err != nil {
			t.Fatal(err)
		}
		fixtureTool(t, "node", "website/review.mjs", site, filepath.Join(out, "site-proof"))
	})
}
