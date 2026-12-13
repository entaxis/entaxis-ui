package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	stdhtml "html"
	"io/fs"
	"os"
	"path/filepath"
	"strings"
	"unicode/utf8"
)

func writeNew(path string, b []byte) error {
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

// The sibling receipt keeps the published directory free of build metadata.
// Refuse to replace an unknown tree or erase someone's edits on rebuild.
func fingerprint(dir string) ([]byte, error) {
	sum := sha256.New()
	err := fs.WalkDir(os.DirFS(dir), ".", func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() {
			fmt.Fprintf(sum, "dir %q\n", path)
			return nil
		}
		if !d.Type().IsRegular() {
			return fmt.Errorf("unexpected file %s", path)
		}
		b, err := os.ReadFile(filepath.Join(dir, path))
		if err != nil {
			return err
		}
		fmt.Fprintf(sum, "%x %q\n", sha256.Sum256(b), path)
		return nil
	})
	return sum.Sum(nil), err
}

func fileContent(name string, raw json.RawMessage) (string, error) {
	var content *string
	if json.Unmarshal(raw, &content) != nil || content == nil || name == "index.html" && strings.TrimSpace(*content) == "" {
		return "", fmt.Errorf("invalid file content for %q", name)
	}
	return *content, nil
}

// Keep accepted styles external and last in the cascade for each published page.
func projectStyles(project string, files map[string]json.RawMessage) error {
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
	_, duplicate := files[sheet]
	if _, err := os.Lstat(filepath.Join(project, "assets", sheet)); err == nil || duplicate {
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
	for name, raw := range files {
		if !strings.HasSuffix(name, ".html") {
			continue
		}
		html, err := fileContent(name, raw)
		if err != nil {
			return err
		}
		before, after, found := strings.Cut(html, "</head>")
		href := strings.Repeat("../", strings.Count(name, "/")) + sheet
		if !found || strings.Count(before, "<head>") != 1 || strings.Contains(after, "</head>") ||
			strings.Contains(before, "<body") || strings.Contains(before, `href="`+href+`"`) {
			return fmt.Errorf("cannot link %s in %q", sheet, name)
		}
		if !strings.Contains(after, "<body") || strings.Contains(after, "data-entaxis-page=") {
			return fmt.Errorf("cannot scope %s in %q", sheet, name)
		}
		after = strings.Replace(after, "<body", `<body data-entaxis-page="`+stdhtml.EscapeString(name)+`"`, 1)
		files[name], _ = json.Marshal(before + `<link rel="stylesheet" href="` + href + `"></head>` + after)
	}
	files[sheet], _ = json.Marshal(string(css))
	return nil
}

func publish(out, project string, files map[string]json.RawMessage) error {
	if err := publishDirectory(out, project, files, ".entaxis-ui", 0755); err != nil {
		return err
	}
	fmt.Println(filepath.Join(out, "index.html"))
	return nil
}

// The test UI contains private model sources. It has a separate receipt so a
// developer tool can never replace a previously published application.
func publishDirectory(out, project string, files map[string]json.RawMessage, suffix string, mode fs.FileMode) error {
	if _, ok := files["index.html"]; !ok {
		return errors.New("publication has no index.html")
	}
	out = filepath.Clean(out)
	parent := filepath.Dir(out)
	receipt := filepath.Join(parent, "."+filepath.Base(out)+suffix)
	if err := os.MkdirAll(parent, 0755); err != nil {
		return err
	}
	assets := filepath.Join(project, "assets")
	if dir, e := filepath.EvalSymlinks(assets); e == nil {
		root, err := filepath.Abs(dir)
		if err != nil {
			return err
		}
		resolved, err := filepath.EvalSymlinks(parent)
		if err != nil {
			return err
		}
		base, err := filepath.Abs(resolved)
		if err != nil {
			return err
		}
		rel, err := filepath.Rel(root, filepath.Join(base, filepath.Base(out)))
		if err != nil || rel == "." || filepath.IsLocal(rel) {
			return errors.New("output must be outside project assets")
		}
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
	add := func(name string, b []byte) error {
		if !fs.ValidPath(name) || name == "." || strings.Contains(name, "\\") {
			return fmt.Errorf("invalid output path %q", name)
		}
		dest := filepath.Join(stage, name)
		if err := os.MkdirAll(filepath.Dir(dest), 0755); err != nil {
			return err
		}
		return writeNew(dest, b)
	}
	for path, raw := range files {
		data, err := fileContent(path, raw)
		if err != nil {
			return err
		}
		if err = add(path, []byte(data)); err != nil {
			return err
		}
	}
	if info, e := os.Lstat(assets); e == nil {
		if !info.IsDir() {
			return errors.New("assets must be a directory")
		}
		err = fs.WalkDir(os.DirFS(assets), ".", func(path string, d fs.DirEntry, err error) error {
			if err != nil || d.IsDir() {
				return err
			}
			if !d.Type().IsRegular() {
				return fmt.Errorf("non-file asset %s", path)
			}
			b, err := os.ReadFile(filepath.Join(assets, path))
			if err != nil {
				return err
			}
			return add(path, b)
		})
		if err != nil {
			return err
		}
	} else if !errors.Is(e, fs.ErrNotExist) {
		return e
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
	existed := err == nil
	if existed {
		if !info.IsDir() {
			return fmt.Errorf("%s is not a directory", out)
		}
		if marker, err := os.Lstat(receipt); err != nil || !marker.Mode().IsRegular() {
			return fmt.Errorf("missing or invalid receipt for %s", out)
		}
		prior, err := os.ReadFile(receipt)
		actual, e := fingerprint(out)
		if err != nil || e != nil || !bytes.Equal(prior, actual) {
			return fmt.Errorf("unmanaged or modified directory %s, choose a new --out", out)
		}
		if err = os.Rename(out, backup); err != nil {
			return err
		}
	} else if !errors.Is(err, fs.ErrNotExist) {
		return err
	}
	if !existed {
		// Exclusive creation refuses a pre-existing file, directory or symlink.
		if err = writeNew(receipt, digest); err != nil {
			return err
		}
	}
	err = os.Rename(stage, out)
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
