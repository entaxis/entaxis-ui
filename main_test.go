package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

func testRelease(t *testing.T) string {
	t.Helper()
	root := os.Getenv("ENTAXIS_HOME")
	if root == "" {
		t.Skip("set ENTAXIS_HOME to an unpacked Entaxis release")
	}
	return root
}

func read(t *testing.T, file string) string {
	t.Helper()
	data, err := os.ReadFile(file)
	if err != nil {
		t.Fatal(err)
	}
	return string(data)
}

func testHost(t *testing.T) commandHost {
	h := commandHost{testRelease(t), t.TempDir()}
	if err := os.CopyFS(filepath.Join(h.work, "sdk"), library); err != nil {
		t.Fatal(err)
	}
	return h
}

func TestOutputProtection(t *testing.T) {
	h := testHost(t)
	root := t.TempDir()
	output := filepath.Join(root, "site")
	marker := filepath.Join(root, ".site.entaxis-ui")
	files := map[string]json.RawMessage{"index.html": []byte(`"site"`)}
	if err := writeNew(marker, []byte("mine")); err != nil {
		t.Fatal(err)
	}
	if h.publish(output, root, files) == nil || read(t, marker) != "mine" {
		t.Fatal("overwrote a sibling")
	}
	if _, err := os.Stat(output); !os.IsNotExist(err) {
		t.Fatal("published despite failure")
	}
	if err := h.publish(filepath.Join(root, "assets", "site"), root, files); err == nil {
		t.Fatal("recursive output")
	}
	for _, bad := range []string{"null", `" "`, "false"} {
		if _, err := fileContent("index.html", []byte(bad)); err == nil {
			t.Fatal(bad)
		}
	}
}

func TestPublicationPaths(t *testing.T) {
	h := testHost(t)
	root := t.TempDir()
	out := filepath.Join(root, "site")
	for _, path := range []string{"../escaped", "/abs", "./index.html", "a//b", "a/../b", "."} {
		if err := h.publish(out, root, map[string]json.RawMessage{"index.html": []byte(`"site"`), path: []byte(`"test"`)}); err == nil {
			t.Fatal(path)
		}
	}
	if err := os.Mkdir(filepath.Join(root, "assets"), 0755); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(root, filepath.Join(root, "assets", "link")); err != nil {
		t.Fatal(err)
	}
	if err := h.publish(out, root, map[string]json.RawMessage{"index.html": []byte(`"site"`)}); err == nil {
		t.Fatal("copied symlink")
	}
}
