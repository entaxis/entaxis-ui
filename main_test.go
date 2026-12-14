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

// An installed executable is optional. Re-enter main in an isolated child
// when running the tests from source.
func TestMain(m *testing.M) {
	if os.Getenv("GO_WANT_UI_CLI") == "1" {
		main()
		return
	}
	os.Exit(m.Run())
}

func testRelease(t *testing.T) string {
	t.Helper()
	root := os.Getenv("ENTAXIS_HOME")
	if root == "" {
		if os.Getenv("UI_BROWSER") == "1" || os.Getenv("UI_CLI") != "" {
			t.Fatal("set ENTAXIS_HOME for integration tests")
		}
		t.Skip("set ENTAXIS_HOME to an unpacked Entaxis release")
	}
	return root
}

// Exercise the compiled program the way a reader does. No shell, tool scheduler,
// build system, Go toolchain, Node, or sibling checkout is visible on the PATH.
func driver(t *testing.T) func(bool, ...string) string {
	t.Helper()
	home := t.TempDir()
	env := []string{"PATH=", "HOME=" + home, "TMPDIR=" + home, "ENTAXIS_HOME=" + testRelease(t)}
	bin := os.Getenv("UI_CLI")
	if bin == "" {
		var err error
		bin, err = os.Executable()
		if err != nil {
			t.Fatal(err)
		}
		env = append(env, "GO_WANT_UI_CLI=1")
	}
	return func(ok bool, args ...string) string {
		t.Helper()
		cmd := exec.Command(bin, args...)
		cmd.Env = env
		var stderr bytes.Buffer
		cmd.Stderr = &stderr
		data, err := cmd.Output()
		if (err == nil) != ok {
			t.Fatalf("%v: %v\n%s\n%s", args, err, data, stderr.String())
		}
		return string(data)
	}
}

func read(t *testing.T, file string) string {
	t.Helper()
	data, err := os.ReadFile(file)
	if err != nil {
		t.Fatal(err)
	}
	return string(data)
}

func TestReadmeTabs(t *testing.T) {
	ui := driver(t)
	_, block, found := strings.Cut(read(t, "README.md"), "```jsx\n")
	source, _, closed := strings.Cut(block, "\n```")
	if !found || !closed {
		t.Fatal("missing README JSX example")
	}
	app := t.TempDir()
	if err := os.WriteFile(filepath.Join(app, "index.spec"), []byte(source+"\n"), 0644); err != nil {
		t.Fatal(err)
	}
	output := ui(true, "render", app)
	if strings.Count(output, `type="radio"`) != 2 || strings.Count(output, " checked") != 1 || strings.Contains(output, "<script") {
		t.Fatal(output)
	}
}

func TestIndependentPage(t *testing.T) {
	ui := driver(t)
	root := t.TempDir()
	app := filepath.Join(root, "my first project")
	site := filepath.Join(root, "site")
	spec := filepath.Join(app, "index.spec")
	html := filepath.Join(site, "index.html")
	ui(true, "init", app)
	ui(false, "init", app)
	ui(true, "build", app, "--out", site)
	source := read(t, spec)
	if source != read(t, "website/hello/index.spec") || strings.Contains(source, "decl(") || strings.Contains(source, "jsx_project") {
		t.Fatal("unexpected scaffolding")
	}
	if files, err := os.ReadDir(site); err != nil || len(files) != 2 || files[0].Name() != "index.html" || files[1].Name() != "theme.css" {
		t.Fatalf("starter should contain just the document and its theme, got %v, %v", files, err)
	}
	got := read(t, html)
	if got != ui(true, "render", app) || !strings.Contains(got, "Hello, world.") || strings.Contains(got, "<script") {
		t.Fatal(got)
	}
	tree := ui(true, "tree", app)
	if !json.Valid([]byte(tree)) || !strings.Contains(tree, "Hello, world.") || strings.Contains(tree, "<h1") {
		t.Fatal(tree)
	}
	ui(true, "test", app)
	if !strings.Contains(got, "<title>Hello, world.</title>") {
		t.Fatal("heading did not supply the title")
	}
	ui(false, "render", app, "--page", "missing.html")
	edit := func(b string) {
		if err := os.WriteFile(spec, []byte(b), 0644); err != nil {
			t.Fatal(err)
		}
	}
	edit(strings.Replace(source, "use entaxis-ui-kit;", "use entaxis-ui-kit, storage;", 1))
	ui(false, "test", app)
	ui(false, "render", app)
	ui(false, "test", app, "--ui", "--no-open", "--out", filepath.Join(root, "offline"))
	edit(source)
	theme := filepath.Join(app, "theme.spec")
	palette := read(t, "website/hello/theme.spec")
	if err := os.WriteFile(theme, []byte(strings.Replace(palette, "[13, 77, 145]", "[255, 255, 255]", 1)), 0644); err != nil {
		t.Fatal(err)
	}
	ui(false, "build", app, "--out", site)
	if read(t, html) != got {
		t.Fatal("failed build changed published site")
	}
	if err := os.WriteFile(theme, []byte(palette), 0644); err != nil {
		t.Fatal(err)
	}
	edit(strings.Replace(source, "world", "<b>A & B</b>", 1))
	ui(true, "build", app, "--out", site)
	if !strings.Contains(read(t, filepath.Join(site, "theme.css")), "rgb(13,77,145)") {
		t.Fatal("theme.spec was ignored")
	}
	if !strings.Contains(read(t, html), "&lt;b&gt;A &amp; B&lt;/b&gt;") {
		t.Fatal("unescaped text")
	}
	if err := os.WriteFile(html, []byte("edited"), 0644); err != nil {
		t.Fatal(err)
	}
	ui(false, "build", app, "--out", site)
	if read(t, html) != "edited" {
		t.Fatal("overwrote a manual edit")
	}
}

func TestFormModel(t *testing.T) {
	ui := driver(t)
	for _, sample := range []struct {
		name, value string
		revision    int
	}{{"save", "Mira", 2}, {"refuse", "Ada", 2}, {"retry", "Lee", 4}} {
		data := ui(true, "simulate", "examples/form", "--scenario", sample.name)
		var result struct {
			Ok    bool
			State struct {
				Value    string
				Revision int
			}
		}
		if json.Unmarshal([]byte(data), &result) != nil || !result.Ok || result.State.Value != sample.value || result.State.Revision != sample.revision {
			t.Fatal(sample.name)
		}
	}
	cases := ui(true, "derive", "examples/form")
	if !strings.Contains(cases, "scenarios:") || strings.Count(cases, "- name:") != 17 {
		t.Fatal("missing derived cases")
	}
	data := ui(true, "random-walk", "examples/form", "--walks", "100")
	var result struct {
		Ok        bool
		Walks     int
		Truncated bool
	}
	if json.Unmarshal([]byte(data), &result) != nil || !result.Ok || result.Walks != 100 || result.Truncated {
		t.Fatal(data)
	}
}

func TestBreakpoints(t *testing.T) {
	ui := driver(t)
	for _, c := range []struct {
		card  string
		score int
	}{{"320", 10766}, {"360", 11406}, {"385", 0}} {
		param := "min_card=" + c.card
		grid := ui(true, "optimize", "--param", param)
		climb := ui(true, "hill-climb", "--param", param)
		var all struct {
			Candidates int
			Best       *struct{ Value float64 }
		}
		var path struct {
			Best struct {
				Feasible bool
				Score    int
			}
			Layout *struct{ Name string }
			Trace  []struct{ Score int }
		}
		if json.Unmarshal([]byte(grid), &all) != nil || json.Unmarshal([]byte(climb), &path) != nil || all.Candidates != 42 {
			t.Fatal(param)
		}
		if c.score == 0 {
			if all.Best != nil || path.Best.Feasible || path.Layout != nil {
				t.Fatal("applied infeasible grid")
			}
			continue
		}
		if all.Best == nil || all.Best.Value != float64(c.score) || path.Best.Score != c.score || !path.Best.Feasible || path.Layout == nil || path.Layout.Name != "tiles" {
			t.Fatal(param)
		}
		for i, step := range path.Trace {
			if i > 0 && step.Score >= path.Trace[i-1].Score {
				t.Fatal("non-improving step")
			}
		}
	}
}

func TestProjectStyles(t *testing.T) {
	ui, app, out := driver(t), t.TempDir(), filepath.Join(t.TempDir(), "site")
	ui(true, "init", app)
	page, tree := ui(true, "render", app), ui(true, "tree", app)
	const css = `#title::after { content: "¶ </style>" }`
	const link = `<link rel="stylesheet" href="entaxis.ui.css">`
	if err := writeNew(filepath.Join(app, "entaxis.ui.css"), []byte(css)); err != nil {
		t.Fatal(err)
	}
	ui(true, "build", app, "--out", out)
	want := strings.Replace(page, "</head>", link+"</head>", 1)
	want = strings.Replace(want, "<body", `<body data-entaxis-page="index.html"`, 1)
	if ui(true, "render", app) != want || read(t, filepath.Join(out, "index.html")) != want ||
		read(t, filepath.Join(out, "entaxis.ui.css")) != css || ui(true, "tree", app) != tree {
		t.Fatal("expected a final external stylesheet and an unchanged tree")
	}
}

func TestProjectStylePaths(t *testing.T) {
	root := t.TempDir()
	path := filepath.Join(root, "entaxis.ui.css")
	if err := writeNew(path, []byte("body{}")); err != nil {
		t.Fatal(err)
	}
	files := map[string]json.RawMessage{"a/b/index.html": []byte(`"<head></head><body></body>"`)}
	if err := projectStyles(root, files); err != nil {
		t.Fatal(err)
	}
	if html, _ := fileContent("a/b/index.html", files["a/b/index.html"]); !strings.Contains(html, `href="../../entaxis.ui.css"`) ||
		!strings.Contains(html, `data-entaxis-page="a/b/index.html"`) {
		t.Fatal(html)
	}
	if projectStyles(root, files) == nil || projectStyles(root, map[string]json.RawMessage{"index.html": []byte(`"<head>"`)}) == nil {
		t.Fatal("accepted a collision or malformed page")
	}
	dir := t.TempDir()
	if err := os.Symlink(path, filepath.Join(dir, "entaxis.ui.css")); err != nil {
		t.Fatal(err)
	}
	if projectStyles(dir, map[string]json.RawMessage{}) == nil {
		t.Fatal("accepted linked stylesheet")
	}
}

func TestOutputProtection(t *testing.T) {
	root := t.TempDir()
	output := filepath.Join(root, "site")
	marker := filepath.Join(root, ".site.entaxis-ui")
	files := map[string]json.RawMessage{"index.html": []byte(`"site"`)}
	if err := writeNew(marker, []byte("mine")); err != nil {
		t.Fatal(err)
	}
	if publish(output, root, files) == nil || read(t, marker) != "mine" {
		t.Fatal("overwrote a sibling")
	}
	if _, err := os.Stat(output); !os.IsNotExist(err) {
		t.Fatal("published despite failure")
	}
	if err := publish(filepath.Join(root, "assets", "site"), root, files); err == nil {
		t.Fatal("recursive output")
	}
	for _, bad := range []string{"null", `" "`, "false"} {
		if _, err := fileContent("index.html", []byte(bad)); err == nil {
			t.Fatal(bad)
		}
	}
}

func TestPublicationPaths(t *testing.T) {
	root := t.TempDir()
	out := filepath.Join(root, "site")
	for _, path := range []string{"../escaped", "/abs", "./index.html", "a//b", "a/../b", "."} {
		if err := publish(out, root, map[string]json.RawMessage{"index.html": []byte(`"site"`), path: []byte(`"test"`)}); err == nil {
			t.Fatal(path)
		}
	}
	if err := os.Mkdir(filepath.Join(root, "assets"), 0755); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(root, filepath.Join(root, "assets", "link")); err != nil {
		t.Fatal(err)
	}
	if err := publish(out, root, map[string]json.RawMessage{"index.html": []byte(`"site"`)}); err == nil {
		t.Fatal("copied symlink")
	}
}
