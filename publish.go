package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"strings"
	"unicode/utf8"
)

func writeNew(path string, b []byte) error {
	if err := os.MkdirAll(filepath.Dir(path), 0755); err != nil {
		return err
	}
	f, err := os.OpenFile(path, os.O_CREATE|os.O_WRONLY|os.O_EXCL, 0644)
	if err != nil {
		return err
	}
	if _, err = f.Write(b); err != nil {
		f.Close()
		return err
	}
	return f.Close()
}

// Receipt hashing and asset copying both reject links and special files.
func walk(dir string, visit func(string, bool, []byte) error) error {
	return fs.WalkDir(os.DirFS(dir), ".", func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() {
			return visit(path, true, nil)
		}
		if !d.Type().IsRegular() {
			return fmt.Errorf("unexpected file %s", path)
		}
		b, err := os.ReadFile(filepath.Join(dir, path))
		if err != nil {
			return err
		}
		return visit(path, false, b)
	})
}

func fingerprint(dir string) ([]byte, error) {
	sum := sha256.New()
	err := walk(dir, func(path string, directory bool, b []byte) error {
		if directory {
			fmt.Fprintf(sum, "dir %q\n", path)
		} else {
			fmt.Fprintf(sum, "%x %q\n", sha256.Sum256(b), path)
		}
		return nil
	})
	return sum.Sum(nil), err
}

func copyAssets(dir, dest string) error {
	info, err := os.Lstat(dir)
	if errors.Is(err, fs.ErrNotExist) {
		return nil
	}
	if err != nil || !info.IsDir() {
		return errors.New("assets must be a directory")
	}
	return walk(dir, func(path string, directory bool, b []byte) error {
		if directory {
			return nil
		}
		if strings.HasSuffix(path, ".entaxis-ui-runner") || bytes.Contains(b, []byte("globalThis.entaxisProject = {")) {
			return errors.New("private Studio review in assets")
		}
		return writeNew(filepath.Join(dest, path), b)
	})
}

func writeFiles(stage string, files map[string]json.RawMessage) error {
	for name, raw := range files {
		if !fs.ValidPath(name) || name == "." || strings.Contains(name, "\\") {
			return fmt.Errorf("invalid output path %q", name)
		}
		data, err := fileContent(name, raw)
		if err != nil {
			return err
		}
		if err = writeNew(filepath.Join(stage, name), []byte(data)); err != nil {
			return err
		}
	}
	return nil
}

func fileContent(name string, raw json.RawMessage) (string, error) {
	var content *string
	if json.Unmarshal(raw, &content) != nil || content == nil || name == "index.html" && strings.TrimSpace(*content) == "" {
		return "", fmt.Errorf("invalid file content for %q", name)
	}
	return *content, nil
}

// Keep accepted styles external and last in the cascade for each published page.
func (h commandHost) projectStyles(project, source string, catalog []string, files map[string]json.RawMessage) error {
	const sheet = "entaxis.ui.css"
	path := filepath.Join(project, sheet)
	info, err := os.Lstat(path)
	if errors.Is(err, fs.ErrNotExist) {
		return nil
	}
	if err != nil {
		return err
	}
	if !info.Mode().IsRegular() {
		return fmt.Errorf("%s must be a regular file", sheet)
	}
	if _, err := os.Lstat(filepath.Join(project, "assets", sheet)); err == nil {
		return fmt.Errorf("duplicate publication path %q", sheet)
	} else if !errors.Is(err, fs.ErrNotExist) {
		return err
	}
	css, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	if !utf8.Valid(css) {
		return fmt.Errorf("%s must be UTF-8", sheet)
	}
	args := append(worldPaths(h.root, catalog...), "-w", filepath.Join(h.work, "sdk/2-web/entaxis-ui-sheet.spec"),
		"--closure", "entaxis-ui-sheet", "query", "@entaxis-ui-sheet/link", "--in", source, "--lines", "--exit-status")
	linked, err := isolatedSystems(h.root, h.work, args...).Output()
	if err != nil {
		return fmt.Errorf("cannot link %s: %w", sheet, err)
	}
	if err = json.Unmarshal(linked, &files); err != nil {
		return err
	}
	files[sheet], _ = json.Marshal(string(css))
	return nil
}

// Resolve aliases before creating output, even when the last components are new.
func destination(path string) (string, error) {
	path, err := filepath.Abs(path)
	if err != nil {
		return "", err
	}
	real, err := filepath.EvalSymlinks(path)
	if !errors.Is(err, fs.ErrNotExist) {
		return real, err
	}
	parent, err := destination(filepath.Dir(path))
	return filepath.Join(parent, filepath.Base(path)), err
}

// Only the runner supplies its own assets. Protect the application's asset
// directory in both modes and keep the two kinds of receipt separate.
func (h commandHost) publishDirectory(out, project, assets string, files map[string]json.RawMessage) error {
	if _, ok := files["index.html"]; !ok {
		return errors.New("publication has no index.html")
	}
	out = filepath.Clean(out)
	source := filepath.Join(project, "assets")
	root, err := destination(source)
	if err != nil {
		return err
	}
	target, err := destination(out)
	if err != nil {
		return err
	}
	rel, err := filepath.Rel(strings.ToLower(root), strings.ToLower(target))
	if err != nil || filepath.IsLocal(rel) {
		return errors.New("output must be outside project assets")
	}
	suffix, mode := ".entaxis-ui", fs.FileMode(0755)
	if assets == "" {
		assets = source
	} else {
		suffix, mode = ".entaxis-ui-runner", 0700
	}
	parent := filepath.Dir(out)
	receipt := filepath.Join(parent, "."+filepath.Base(out)+suffix)
	if err = os.MkdirAll(parent, 0755); err != nil {
		return err
	}
	scratch, err := os.MkdirTemp(parent, ".publish-")
	if err != nil {
		return err
	}
	defer func() {
		if scratch != "" {
			os.RemoveAll(scratch)
		}
	}()
	stage := filepath.Join(scratch, "site")
	if err = os.Mkdir(stage, mode); err != nil {
		return err
	}
	if err = writeFiles(stage, files); err != nil {
		return err
	}
	if err = copyAssets(assets, stage); err != nil {
		return err
	}
	digest, err := fingerprint(stage)
	if err != nil {
		return err
	}
	stamp := filepath.Join(scratch, "receipt")
	if err = writeNew(stamp, digest); err != nil {
		return err
	}
	backup := filepath.Join(scratch, "previous")
	info, err := os.Lstat(out)
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
		return err
	}
	marker, err := os.Lstat(receipt)
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
		return err
	}
	directory := info != nil && info.IsDir()
	regular := marker != nil && marker.Mode().IsRegular()
	var prior []byte
	if directory && regular {
		prior, err = os.ReadFile(receipt)
		if err != nil {
			return err
		}
	}
	// The host may be scheduled out while Entaxis decides. Check the same
	// receipt and the moved directory again before installing the staged tree.
	unchanged := func(dir string) bool {
		d, _ := os.Lstat(dir)
		m, _ := os.Lstat(receipt)
		if !directory || !regular || !os.SameFile(info, d) || !os.SameFile(marker, m) {
			return false
		}
		data, err := os.ReadFile(receipt)
		if err != nil || !bytes.Equal(data, prior) {
			return false
		}
		actual, err := fingerprint(dir)
		return err == nil && bytes.Equal(prior, actual)
	}
	decision, err := h.call("publish", nil, info != nil, directory, marker != nil, regular, unchanged(out))
	if err != nil {
		return fmt.Errorf("%s: %w", out, err)
	}
	existed := string(decision) == "replace"
	switch string(decision) {
	case "replace":
		err = os.Rename(out, backup)
	case "create":
		err = writeNew(receipt, digest)
	default:
		return errors.New("invalid publication decision")
	}
	if err != nil {
		return err
	}
	if existed && !unchanged(backup) {
		err = fmt.Errorf("%s changed during publication", out)
	} else {
		err = os.Rename(stage, out)
	}
	if err != nil && !existed {
		os.Remove(receipt)
	}
	if err == nil && existed {
		err = os.Rename(stamp, receipt)
		if err != nil {
			if e := os.Rename(out, stage); e != nil {
				scratch = ""
				return fmt.Errorf("%w, previous output saved at %s", err, backup)
			}
		}
	}
	if err != nil && existed {
		if e := os.Rename(backup, out); e != nil {
			scratch = ""
			return fmt.Errorf("%w, previous output saved at %s", err, backup)
		}
	}
	return err
}
