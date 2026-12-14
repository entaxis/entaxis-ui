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
