package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"strings"
)

var catalogFiles = []string{"std/html.spec", "pillars/information.spec", "pillars/logic.spec"}

const interpreterDigest = "5607638626307ccf620a35c3b69196752e76068e3042911221e9f240a8c1bbc1"

// The editor opts in to a local compiler. Ordinary sites ship none of this.
// A classic script carries the gzip bytes and .spec files so file:// works too.
func playgroundFiles(root, project string, out map[string]json.RawMessage) error {
	wasm, err := os.ReadFile(filepath.Join(project, "runtime", "entaxis_systems.wasm.gz"))
	if err != nil {
		return err
	}
	if fmt.Sprintf("%x", sha256.Sum256(wasm)) != interpreterDigest {
		return fmt.Errorf("unexpected Entaxis playground runtime")
	}
	sources := map[string]string{}
	err = fs.WalkDir(library, ".", func(path string, d fs.DirEntry, err error) error {
		if err != nil || d.IsDir() {
			return err
		}
		if !strings.HasSuffix(path, ".spec") || strings.HasPrefix(path, "website/") || path == "spec/entaxis-ui-fitting.spec" ||
			path == "spec/entaxis-ui-surface.spec" || path == "spec/entaxis-ui-forms.spec" ||
			path == "targets/web/entaxis-ui-surface-web.spec" {
			return nil
		}
		data, err := library.ReadFile(path)
		if err != nil {
			return err
		}
		if path == "targets/defaults/theme.spec" {
			path = "theme.spec"
		}
		sources[path] = string(data)
		return nil
	})
	if err != nil {
		return err
	}
	listing, err := library.ReadFile("website/entaxis-ui-output.spec")
	if err != nil {
		return err
	}
	sources["entaxis-ui-output.spec"] = string(listing)
	for _, name := range catalogFiles {
		b, err := os.ReadFile(filepath.Join(root, "systems/specs", name))
		if err != nil {
			return err
		}
		sources[name] = string(b)
	}
	payload, err := json.Marshal(map[string]any{"module": wasm, "files": sources})
	if err != nil {
		return err
	}
	add := func(name, text string) error {
		if _, exists := out[name]; exists {
			return fmt.Errorf("reserved playground path %q", name)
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
	return add("playground-runtime.js", "globalThis.entaxisPlayground = "+string(payload)+";\n")
}
