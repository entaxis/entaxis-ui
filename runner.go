package main

import (
	"crypto/sha256"
	"embed"
	"encoding/json"
	"fmt"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"time"
)

// Separate from library so neither a starter nor the public playground carries this tool.
//
//go:embed runner/*.spec runner/assets/* website/assets/interpreter.js website/assets/site.css website/assets/mark.svg
//go:embed website/assets/inter-deck.woff2 website/assets/OFL.txt website/runtime/entaxis_systems.wasm.gz
var runner embed.FS

//go:embed runner/entaxis-ui-evolve.spec
var evolutionPolicy string

func runUI(root, work, dir, out string, world []string, p project, explicit, open bool, live *liveProject) error {
	sources, cases, err := runnerSources(root, work, world, p.System)
	if err != nil {
		return err
	}
	selected := ""
	for _, c := range cases {
		if c.Name == p.Scenario {
			selected = c.Name
		}
	}
	if selected == "" {
		if explicit {
			return fmt.Errorf("unknown scenario %q of %s", p.Scenario, p.System)
		}
		if len(cases) == 0 {
			return fmt.Errorf("no scenarios in %s", p.System)
		}
		selected = cases[0].Name
	}
	if live != nil {
		out = filepath.Join(work, "live")
		// serve owns the current source files, including changes after startup.
		sources = nil
	}
	if out == "" {
		cache, err := os.UserCacheDir()
		if err != nil {
			return err
		}
		abs, err := filepath.Abs(dir)
		if err != nil {
			return err
		}
		key := fmt.Sprintf("%x", sha256.Sum256([]byte(abs+"\x00"+p.System)))
		out = filepath.Join(cache, "entaxis-ui", "scenarios", key[:24])
	}
	out, err = filepath.Abs(out)
	if err != nil {
		return err
	}

	// Compile the runner itself in its own closure. It receives scenario metadata,
	// never declarations from the project being tested.
	catalog := map[string]any{"owner": p.System, "selected": selected, "scenarios": cases, "live": live != nil}
	// Measure one full publication including asset writes in a fresh directory.
	// Model-only projects have no publisher. A failed publication must still allow repair in dev.
	if live != nil && live.Scenario != "" {
		if self, e := os.Executable(); e == nil {
			build := exec.Command(self, "build", dir, "--out", filepath.Join(work, "clean"))
			build.Stderr = os.Stderr
			start := time.Now()
			if build.Run() == nil {
				catalog["clean_build_ms"] = time.Since(start).Milliseconds()
			}
		}
	}
	meta, err := json.Marshal(catalog)
	if err != nil {
		return err
	}
	tool := filepath.Join(work, "tool")
	if err = os.CopyFS(tool, runner); err != nil {
		return err
	}
	dest := filepath.Join(work, "runner.json")
	args := []string{"-w", filepath.Join(tool, "runner"), "-w", filepath.Join(work, "targets/web/entaxis-ui-code-web.spec"),
		"-w", filepath.Join(work, "targets/web/entaxis-ui-surface-web.spec"),
		"-w", filepath.Join(work, "spec/entaxis-ui-surface.spec")}
	for _, name := range catalogFiles {
		args = append(args, "-w", filepath.Join(root, "systems/specs", name))
	}
	args = append(args, "--closure", "entaxis-ui-runner", "simulate", "--system", "entaxis-ui-runner/App", "--scenario", "build", "--param", "project="+string(meta), "--field", "files", "--as", "json", "--out", dest)
	cmd := exec.Command(filepath.Join(root, "bin", "entaxis-realize"), args...)
	cmd.Env = append(os.Environ(), "ENTAXIS_RUN_HOME="+filepath.Join(work, "run"))
	cmd.Stderr = os.Stderr
	if err = cmd.Run(); err != nil {
		return fmt.Errorf("build scenario runner: %w", err)
	}
	data, err := os.ReadFile(dest)
	if err != nil {
		return err
	}
	var files map[string]json.RawMessage
	if err = json.Unmarshal(data, &files); err != nil {
		return err
	}

	// Only the private output includes the project. A local script carries the
	// sources and interpreter for file URLs, loaded on the first run.
	wasm, err := runner.ReadFile("website/runtime/entaxis_systems.wasm.gz")
	if err != nil {
		return err
	}
	if fmt.Sprintf("%x", sha256.Sum256(wasm)) != interpreterDigest {
		return fmt.Errorf("unexpected Entaxis runtime")
	}
	projectData := map[string]any{"module": wasm, "files": sources, "live": live}
	if live != nil {
		projectData["policy"] = evolutionPolicy
		policies := map[string]string{}
		for _, name := range []string{"entaxis-ui-observations.spec", "entaxis-ui-history.spec"} {
			body, err := runner.ReadFile("runner/" + name)
			if err != nil {
				return err
			}
			policies["./"+name] = string(body)
		}
		projectData["inspection"] = policies
	}
	payload, err := json.Marshal(projectData)
	if err != nil {
		return err
	}
	assets := filepath.Join(tool, "runner", "assets")
	if err = writeNew(filepath.Join(assets, "project.js"), append(append([]byte("globalThis.entaxisProject = "), payload...), ';', '\n')); err != nil {
		return err
	}
	for _, name := range []string{"interpreter.js", "site.css", "mark.svg", "inter-deck.woff2", "OFL.txt", "LICENSE", "THIRD-PARTY-NOTICES"} {
		base := filepath.Join(tool, "website", "assets")
		if name == "LICENSE" || name == "THIRD-PARTY-NOTICES" {
			base = root
		}
		b, err := os.ReadFile(filepath.Join(base, name))
		if err != nil {
			return err
		}
		if err = writeNew(filepath.Join(assets, name), b); err != nil {
			return err
		}
	}
	if err = publishDirectory(out, filepath.Join(tool, "runner"), files, ".entaxis-ui-runner", 0700); err != nil {
		return err
	}
	if live != nil {
		// Serve only the application's public assets, never its project directory.
		scripts := make(map[string]json.RawMessage)
		if p.Playground {
			if err := playgroundFiles(root, dir, scripts); err != nil {
				return err
			}
		}
		app := filepath.Join(out, "app")
		if info, e := os.Lstat(filepath.Join(dir, "assets")); e == nil && info.IsDir() {
			if err := os.CopyFS(app, os.DirFS(filepath.Join(dir, "assets"))); err != nil {
				return err
			}
		}
		for name, value := range scripts {
			text, err := fileContent(name, value)
			if err != nil {
				return err
			}
			if err = writeNew(filepath.Join(app, name), []byte(text)); err != nil {
				return err
			}
		}
		return live.serve(root, work, out, world, open)
	}
	path := filepath.Join(out, "index.html")
	fmt.Println(path)
	if open {
		openRunner((&url.URL{Scheme: "file", Path: filepath.ToSlash(path)}).String())
	}
	return nil
}

func openRunner(link string) {
	name := "xdg-open"
	if runtime.GOOS == "darwin" {
		name = "open"
	}
	if runtime.GOOS != "darwin" && os.Getenv("DISPLAY") == "" && os.Getenv("WAYLAND_DISPLAY") == "" {
		fmt.Fprintln(os.Stderr, "No display found. Open the printed file in a browser.")
		return
	}
	cmd := exec.Command(name, link)
	if err := cmd.Run(); err != nil {
		fmt.Fprintln(os.Stderr, "Open the printed file in a browser.", err)
	}
}
