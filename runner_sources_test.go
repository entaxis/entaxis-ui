package main

import (
	"io/fs"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
)

func TestRunnerSources(t *testing.T) {
	root := os.Getenv("ENTAXIS_HOME")
	if root == "" {
		t.Skip("set ENTAXIS_HOME to an unpacked Entaxis release")
	}
	work := t.TempDir()
	if err := os.CopyFS(filepath.Join(work, "sdk"), library); err != nil {
		t.Fatal(err)
	}
	catalog := filepath.Join(root, "systems", "specs")
	world := func(pkg string, sources ...string) []string {
		args := []string{"-w", "0-spec", "-w", "1-kit", "-w", "2-web", "-w", "targets/web", "-w", "3-web/entaxis-ui-publication.spec"}
		for _, path := range append(sources, filepath.Join(catalog, "std/html.spec"),
			filepath.Join(catalog, "pillars/information.spec"), filepath.Join(catalog, "pillars/logic.spec")) {
			args = append(args, "-w", path)
		}
		return append(args, "--closure", pkg)
	}
	spec := func(file string) string {
		b, err := os.ReadFile(file)
		if err != nil {
			t.Fatal(err)
		}
		return string(b)
	}

	flow := "entaxis-ui-form/ProfileForm"
	// The package is visible both as a file and through the project directory.
	form := world("entaxis-ui-form", "examples/form/entaxis-ui-form.spec", "examples/form")
	original := slices.Clone(form)
	files, suite, err := runnerSources(root, work, form, flow, "retry", true)
	if err != nil {
		t.Fatal(err)
	}
	if !slices.Equal(form, original) || len(files) != 1 || files["entaxis-ui-form.spec"] != spec("examples/form/entaxis-ui-form.spec") {
		t.Fatal("form discovery changed its inputs or included unrelated files")
	}
	cases := suite.Scenarios
	if suite.Selected != "retry" || len(cases) != 3 || cases[0].Name != "save" || cases[0].Steps != 8 || cases[0].Summary == "" ||
		cases[1].Name != "refuse" || cases[1].Steps != 9 || cases[2].Name != "retry" || cases[2].Steps != 6 {
		t.Fatalf("unexpected form cases: %+v", cases)
	}

	starter := world("entaxis-ui-starter", "3-web/starter", "3-web/defaults/theme.spec", "website/hello/index.spec")
	files, suite, err = runnerSources(root, work, starter, "entaxis-ui-starter/Site", "", false)
	if err != nil {
		t.Fatal(err)
	}
	cases = suite.Scenarios
	if !slices.Equal(cases, []runnerCase{{Name: "publish", Steps: 1}}) {
		t.Fatalf("unexpected starter cases: %+v", cases)
	}
	for name, path := range map[string]string{
		"app.spec":                        "website/hello/index.spec",
		"app-theme.spec":                  "3-web/defaults/theme.spec",
		"entaxis-ui-author/000001.spec":   "0-spec/entaxis-ui-author/project.spec",
		"entaxis-ui-document/000001.spec": "2-web/entaxis-ui-document/forms.spec",
		"entaxis-ui-document/000002.spec": "2-web/entaxis-ui-document/tabs.spec",
		"html.spec":                       filepath.Join(catalog, "std/html.spec"),
	} {
		if files[name] != spec(path) {
			t.Errorf("missing or incorrect source %q", name)
		}
	}
	for name := range files {
		if !fs.ValidPath(name) || !strings.HasSuffix(name, ".spec") || strings.ContainsAny(name, ":\\") ||
			name == "kernel.spec" || name == "entaxis-ui-fitting.spec" || strings.HasPrefix(name, "website/") {
			t.Errorf("unexpected logical file %q", name)
		}
	}

	// The publication project depends on ProfileForm. Only its own scenario belongs in the list.
	site := world("entaxis-ui-form-site", "examples/form")
	_, suite, err = runnerSources(root, work, site, "entaxis-ui-form-site/Site", "", false)
	if err != nil || len(suite.Scenarios) != 1 || suite.Scenarios[0].Name != "publish" {
		t.Fatalf("unexpected site scenarios: %+v, %v", suite, err)
	}

	broken := []string{"-w", "examples/form", "--closure", "entaxis-ui-form-site"}
	for _, tc := range []struct {
		system  string
		world   []string
		problem string
	}{
		{"entaxis-ui-form/Missing", form, "unknown system"},
		{flow, site, "closure"},
		{"entaxis-ui-form-site/Site", broken, "ES201"},
	} {
		files, cases, err := runnerSources(root, work, tc.world, tc.system, "", false)
		if err == nil || !strings.Contains(err.Error(), tc.problem) || files != nil || cases != nil {
			t.Errorf("%s should fail with %q, got %v", tc.system, tc.problem, err)
		}
	}
}

func TestRunnerSourceBoundaries(t *testing.T) {
	base, err := filepath.EvalSymlinks(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	dir := filepath.Join(base, "inputs")
	if err := os.Mkdir(dir, 0700); err != nil {
		t.Fatal(err)
	}
	file := filepath.Join(dir, "ok.spec")
	sibling := filepath.Join(dir, "sibling.spec")
	other := filepath.Join(base, "inputs2.spec")
	for _, path := range []string{file, sibling, other} {
		if err := os.WriteFile(path, []byte("example"), 0600); err != nil {
			t.Fatal(err)
		}
	}
	if v, err := runnerReadSpec(file, []string{other, dir, file}); err != nil || v != "example" {
		t.Fatalf("valid overlapping input refused: %v", err)
	}
	check := func(path, root string) {
		t.Helper()
		if _, err := runnerReadSpec(path, []string{root}); err == nil {
			t.Errorf("unexpectedly read %s under %s", path, root)
		}
	}
	check(sibling, file)
	check(other, dir)
	check(dir+"/../inputs2.spec", dir)
	check("relative.spec", dir)

	link := filepath.Join(dir, "linked.spec")
	if err := os.Symlink(other, link); err != nil {
		t.Skipf("symlinks unavailable: %v", err)
	}
	check(link, dir)
	subdir := filepath.Join(dir, "linked-dir")
	if err := os.Symlink(base, subdir); err != nil {
		t.Fatal(err)
	}
	check(filepath.Join(subdir, filepath.Base(other)), dir)
}
