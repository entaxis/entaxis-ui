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

//go:embed studio/web/entaxis-ui-runner.spec
//go:embed runner/assets/* website/assets/interpreter.js website/assets/site.css website/assets/mark.svg
//go:embed website/assets/inter-deck.woff2 website/assets/OFL.txt website/runtime/entaxis_systems.wasm.gz
var runner embed.FS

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
	args := []string{"-w", filepath.Join(tool, "studio/web"), "-w", filepath.Join(work, "sdk", "2-web/entaxis-ui-code-web.spec"),
		"-w", filepath.Join(work, "sdk", "targets/web/entaxis-ui-styles.spec"),
		"-w", filepath.Join(work, "sdk", "targets/web/entaxis-ui-surface-web.spec"),
		"-w", filepath.Join(work, "sdk", "0-spec/entaxis-ui-surface.spec")}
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

	if err = runtimeFiles(root, work, filepath.Join(tool, "website"), sources, live, files); err != nil {
		return err
	}
	assets := filepath.Join(tool, "runner", "assets")
	for _, name := range []string{"interpreter.js", "site.css", "mark.svg", "inter-deck.woff2", "OFL.txt"} {
		b, err := os.ReadFile(filepath.Join(tool, "website", "assets", name))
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
			if err := runtimeFiles(root, work, dir, nil, nil, scripts); err != nil {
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

// Entaxis checks the interpreter and selects the SDK sources in a world that
// excludes the consumer. Only private Studio output receives project data.
func runtimeFiles(root, work, dir string, sources map[string]string, live *liveProject, out map[string]json.RawMessage) error {
	mode, script, prefix := "playground", "playground-runtime.js", "globalThis.entaxisPlayground = "
	if live != nil || sources != nil {
		mode, script, prefix = "offline", "project.js", "globalThis.entaxisProject = "
		if live != nil {
			mode = "live"
		}
	}
	cmd := exec.Command(filepath.Join(root, "bin", "entaxis-systems"),
		"-w", filepath.Join(root, "systems/specs"), "-w", filepath.Join(work, "sdk"),
		"--closure", "entaxis-ui-offline", "run", "--system", "entaxis-ui-offline/Runtime",
		"--entry", "pack", "--execute", "--arg", mode)
	cmd.Dir = dir
	cmd.Env = []string{"HOME=" + work, "TMPDIR=" + work, "ENTAXIS_RUN_HOME=" + filepath.Join(work, "run")}
	cmd.Stderr = os.Stderr
	body, err := cmd.Output()
	if err != nil {
		return fmt.Errorf("package %s runtime: %w", mode, err)
	}
	var data map[string]any
	if err = json.Unmarshal(body, &data); err != nil {
		return err
	}
	if mode != "playground" {
		data["files"], data["live"] = sources, live
	}
	payload, err := json.Marshal(data)
	if err != nil {
		return err
	}
	add := func(name, text string) error {
		if _, exists := out[name]; exists {
			return fmt.Errorf("reserved runtime path %q", name)
		}
		data, err := json.Marshal(text)
		if err == nil {
			out[name] = data
		}
		return err
	}
	for _, name := range []string{"LICENSE", "THIRD-PARTY-NOTICES"} {
		b, err := os.ReadFile(filepath.Join(root, name))
		if err != nil {
			return err
		}
		if err := add(name, string(b)); err != nil {
			return err
		}
	}
	return add(script, prefix+string(payload)+";\n")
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
