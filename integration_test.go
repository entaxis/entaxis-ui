package main

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

func TestPlaygroundRuntime(t *testing.T) {
	damaged := bytes.Clone(interpreter)
	damaged[0] ^= 1
	out := make(map[string]json.RawMessage)
	work := t.TempDir()
	if err := os.CopyFS(filepath.Join(work, "sdk"), library); err != nil {
		t.Fatal(err)
	}
	if err := runtimeFiles(testRelease(t), work, damaged, nil, nil, out); err == nil || len(out) > 0 {
		t.Fatal("accepted a damaged runtime")
	}
	if err := runtimeFiles(testRelease(t), work, interpreter, nil, nil, out); err != nil {
		t.Fatal(err)
	}
	runtime := out["playground-runtime.js"]
	if !bytes.Contains(runtime, []byte("entaxis-ui-starter.spec")) ||
		!bytes.Contains(runtime, []byte("entaxis-ui-output.spec")) ||
		bytes.Contains(runtime, []byte("entaxis-ui-fitting")) || bytes.Contains(runtime, []byte("entaxis-ui-form-site")) {
		t.Fatal("unexpected browser compiler inputs")
	}
}

// Copy every example to its own directory. A site-only dependency must fail here.
func TestGallery(t *testing.T) {
	root := testRelease(t)
	world := []string{"-w", "0-spec", "-w", "1-kit", "-w", "2-web", "-w", "website", "-w", "targets/web"}
	world = append(world, catalogPaths(root)...)
	world = append(world, "--closure", "entaxis-ui-site", "query", "package entaxis-ui-site | select gallery_projects()", "--lines")
	cmd := isolatedSystems(root, t.TempDir(), world...)
	cmd.Stderr = os.Stderr
	data, err := cmd.Output()
	if err != nil {
		t.Fatal(err)
	}
	var pages []struct{ Name, Source string }
	if err := json.Unmarshal(data, &pages); err != nil || len(pages) == 0 {
		t.Fatalf("cannot read gallery examples: %v", err)
	}
	for _, page := range pages {
		t.Run(page.Name, func(t *testing.T) {
			app := t.TempDir()
			if err := os.WriteFile(filepath.Join(app, "index.spec"), []byte(page.Source), 0644); err != nil {
				t.Fatal(err)
			}
			driver(t)(true, "render", app)
		})
	}
}
