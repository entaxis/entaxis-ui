package main

import (
	"context"
	"crypto/sha256"
	"embed"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"time"
)

//go:embed studio/web/entaxis-ui-runner.spec
//go:embed runner/assets/* website/assets/interpreter.js website/assets/site.css website/assets/mark.svg
//go:embed website/assets/inter-deck.woff2 website/assets/OFL.txt
var runner embed.FS

//go:embed website/runtime/entaxis_systems.wasm.gz
var interpreter []byte

func runUI(root, work, dir, out string, world []string, p project) error {
	live := p.Live
	sources, suite, err := runnerSources(root, work, world, p.System, p.Scenario, p.Explicit)
	if err != nil {
		return err
	}
	if live != nil {
		out = filepath.Join(work, "live")
		sources = nil // The server owns live edits.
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

	// Compile Studio separately with only scenario metadata.
	catalog := map[string]any{"owner": p.System, "selected": suite.Selected, "scenarios": suite.Scenarios, "live": live != nil}
	// Time a clean build. Keep dev available for repairs if publication fails.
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
	args := worldPaths(tool, "studio/web")
	args = append(args, worldPaths(filepath.Join(work, "sdk"), p.Studio.SDK...)...)
	args = append(args, worldPaths(root, p.Catalog...)...)
	args = append(args, p.Studio.Build...)
	args = append(args, "project="+string(meta), "--out", dest)
	cmd := engine(context.Background(), root, work, "realize", args)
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

	if err = runtimeFiles(root, work, p, sources, live, files); err != nil {
		return err
	}
	assets := filepath.Join(tool, "runner", "assets")
	for _, name := range p.Studio.Assets {
		b, err := runner.ReadFile("website/assets/" + name)
		if err != nil {
			return err
		}
		if err = writeNew(filepath.Join(assets, name), b); err != nil {
			return err
		}
	}
	if err = (commandHost{root, work}).publishDirectory(out, dir, assets, files); err != nil {
		return err
	}
	if live != nil {
		scripts := make(map[string]json.RawMessage)
		if p.Playground {
			if err := runtimeFiles(root, work, p, nil, nil, scripts); err != nil {
				return err
			}
		}
		app := filepath.Join(out, "app")
		if err := copyAssets(filepath.Join(dir, "assets"), app); err != nil {
			return err
		}
		if err = writeFiles(app, scripts); err != nil {
			return err
		}
		return serve(root, work, append(append(world, p.Studio.Serve...), out), p.Open)
	}
	path := filepath.Join(out, "index.html")
	fmt.Println(path)
	if p.Open {
		openRunner((&url.URL{Scheme: "file", Path: filepath.ToSlash(path)}).String())
	}
	return nil
}

// Entaxis checks the interpreter and selects the SDK sources in a world that
// excludes the consumer. Only private Studio output receives project data.
func runtimeFiles(root, work string, p project, sources map[string]string, live *liveProject, out map[string]json.RawMessage) error {
	args := append(worldPaths(root, p.Catalog...), "-w", filepath.Join(work, "sdk"), "--closure", "entaxis-ui-offline",
		"run", "--system", "entaxis-ui-offline/Runtime", "--entry", "bundle", "--execute",
		"--arg", fmt.Sprint(sources != nil), "--arg", fmt.Sprint(live != nil))
	cmd := isolatedSystems(root, work, args...)
	cmd.Stdin = strings.NewReader(base64.StdEncoding.EncodeToString(interpreter))
	cmd.Stderr = os.Stderr
	body, err := cmd.Output()
	if err != nil {
		return fmt.Errorf("package runtime: %w", err)
	}
	var bundle struct {
		Script, Binding string
		Data            map[string]any
	}
	if err = json.Unmarshal(body, &bundle); err != nil {
		return err
	}
	if live != nil || sources != nil {
		bundle.Data["files"], bundle.Data["live"] = sources, live
	}
	payload, err := json.Marshal(bundle.Data)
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
	for _, name := range p.Notices {
		b, err := os.ReadFile(filepath.Join(root, name))
		if err != nil {
			return err
		}
		if err := add(name, string(b)); err != nil {
			return err
		}
	}
	return add(bundle.Script, "globalThis."+bundle.Binding+" = "+string(payload)+";\n")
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
