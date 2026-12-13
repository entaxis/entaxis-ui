package main

import (
	"encoding/json"
	"fmt"
	"io"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

type runnerCase struct {
	Name    string `json:"name"`
	Summary string `json:"summary"`
	Steps   int    `json:"steps"`
	Explore bool   `json:"explore"`
}

type runnerSuite struct {
	Selected  string
	Scenarios []runnerCase
	Packages  []struct {
		Name, File string
		Parts      []string
	}
}

const discovery = "sdk/studio/analysis/entaxis-ui-discovery.spec"

func isolatedSystems(root, work string, args ...string) *exec.Cmd {
	cmd := exec.Command(filepath.Join(root, "bin", "entaxis-systems"), args...)
	cmd.Env = []string{"HOME=" + work, "TMPDIR=" + work, "ENTAXIS_RUN_HOME=" + filepath.Join(work, "run")}
	return cmd
}

// A plain model directory needs no UI configuration if it offers one scenario suite.
func runnerDefault(root, work, dir string) (string, error) {
	cmd := isolatedSystems(root, work, "-w", dir,
		"-w", filepath.Join(work, discovery), "query", "@entaxis-ui-discovery/suites", "--json")
	cmd.Stderr = os.Stderr
	b, err := cmd.Output()
	if err != nil {
		return "", err
	}
	var systems []string
	if err = json.Unmarshal(b, &systems); err != nil {
		return "", err
	}
	switch len(systems) {
	case 0:
		return "", fmt.Errorf("no scenario suite in %s, select one with --system package/System", dir)
	case 1:
		return systems[0], nil
	default:
		return "", fmt.Errorf("select one with --system from %s", strings.Join(systems, ", "))
	}
}

func runnerSources(root, work string, world []string, system, preferred string, explicit bool) (map[string]string, *runnerSuite, error) {
	pkg, name, ok := strings.Cut(system, "/")
	if !ok || !fs.ValidPath(system) || strings.ContainsAny(name, "/\\") {
		return nil, nil, fmt.Errorf("expected package/System, got %q", system)
	}
	n := len(world)
	if n < 4 || n%2 != 0 || world[n-2] != "--closure" || world[n-1] != pkg {
		return nil, nil, fmt.Errorf("expected a world with --closure %s for %s", pkg, system)
	}

	// Normalize explicit roots before calling Entaxis so relative paths, a
	// system temporary directory alias and overlapping roots resolve consistently.
	world = append([]string(nil), world...)
	var roots []string
	for i := 0; i < n-2; i += 2 {
		if world[i] != "-w" {
			return nil, nil, fmt.Errorf("expected -w before %q", world[i+1])
		}
		path, err := filepath.Abs(world[i+1])
		if err != nil {
			return nil, nil, err
		}
		info, err := os.Lstat(path)
		if err != nil {
			return nil, nil, err
		}
		if !info.IsDir() && !info.Mode().IsRegular() {
			return nil, nil, fmt.Errorf("expected a file or directory as runner input: %q", path)
		}
		path, err = filepath.EvalSymlinks(path)
		if err != nil {
			return nil, nil, err
		}
		world[i+1] = path
		roots = append(roots, path)
	}

	run := func(result any, args ...string) error {
		cmd := isolatedSystems(root, work, append(world, args...)...)
		out, err := cmd.Output()
		if err != nil {
			if exit, ok := err.(*exec.ExitError); ok {
				// Check writes diagnostics to stdout. Query errors go to stderr.
				diagnostic := strings.TrimSpace(string(exit.Stderr))
				if args[0] == "check" && len(out) > 0 {
					diagnostic = strings.TrimSpace(string(out) + "\n" + diagnostic)
				}
				if diagnostic != "" {
					return fmt.Errorf("%s %s: %s", args[0], system, diagnostic)
				}
			}
			return fmt.Errorf("%s %s: %w", args[0], system, err)
		}
		if result != nil {
			if err := json.Unmarshal(out, result); err != nil {
				return fmt.Errorf("read %s metadata for %s: %w", args[0], system, err)
			}
		}
		return nil
	}

	// Query omits packages set aside for errors. Check first to retain the
	// actual diagnostic and avoid reporting those systems as unknown.
	if err := run(nil, "check"); err != nil {
		return nil, nil, err
	}
	world = append(world, "-w", filepath.Join(work, discovery), "--closure", "entaxis-ui-discovery")
	var systems []runnerSuite
	if err := run(&systems, "query", "@entaxis-ui-discovery/suite", "--json", "--set", "system="+system,
		"--set", "preferred="+preferred, "--set", fmt.Sprintf("explicit=%t", explicit)); err != nil {
		return nil, nil, err
	}
	if len(systems) != 1 {
		return nil, nil, fmt.Errorf("unknown system %q", system)
	}
	if len(systems[0].Scenarios) == 0 {
		return nil, nil, fmt.Errorf("system %q has no scenarios", system)
	}
	if systems[0].Selected == "" {
		return nil, nil, fmt.Errorf("unknown scenario %q of %s", preferred, system)
	}
	// Logical names preserve root/part structure without publishing host paths.
	files := make(map[string]string)
	for _, p := range systems[0].Packages {
		if !fs.ValidPath(p.Name) || p.Name == "." || strings.ContainsAny(p.Name, "/\\:") {
			return nil, nil, fmt.Errorf("invalid runner package name %q", p.Name)
		}
		for i, path := range append([]string{p.File}, p.Parts...) {
			key := p.Name + ".spec"
			if i != 0 {
				key = fmt.Sprintf("%s/%06d.spec", p.Name, i)
			}
			if _, found := files[key]; found {
				return nil, nil, fmt.Errorf("duplicate runner source %q", key)
			}
			source, err := runnerReadSpec(path, roots)
			if err != nil {
				return nil, nil, fmt.Errorf("read %s: %w", key, err)
			}
			files[key] = source
		}
	}
	if _, found := files[pkg+".spec"]; !found {
		return nil, nil, fmt.Errorf("missing source package %q", pkg)
	}
	return files, &systems[0], nil
}

func runnerReadSpec(path string, roots []string) (string, error) {
	if !filepath.IsAbs(path) || filepath.Clean(path) != path || filepath.Ext(path) != ".spec" {
		return "", fmt.Errorf("expected a .spec source, got %q", path)
	}
	for _, root := range roots {
		rel, err := filepath.Rel(root, path)
		if err != nil || !filepath.IsLocal(rel) {
			continue
		}
		resolved, err := filepath.EvalSymlinks(path)
		if err != nil {
			return "", err
		}
		if resolved != path {
			return "", fmt.Errorf("symlink in runner source %q", path)
		}
		info, err := os.Lstat(path)
		if err != nil {
			return "", err
		}
		if !info.Mode().IsRegular() {
			return "", fmt.Errorf("expected a regular file at %q", path)
		}
		f, err := os.Open(path)
		if err != nil {
			return "", err
		}
		defer f.Close()
		opened, err := f.Stat()
		if err != nil || !os.SameFile(info, opened) {
			return "", fmt.Errorf("runner source %q changed during discovery", path)
		}
		b, err := io.ReadAll(f)
		return string(b), err
	}
	return "", fmt.Errorf("runner source %q is outside the requested world", path)
}
