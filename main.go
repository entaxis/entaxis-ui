// Command entaxis-ui locates the release and passes a project's declared entry points
// to the Entaxis compiler. All view, projection and search semantics live in .spec files.
package main

import (
	"context"
	"crypto/sha256"
	"embed"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

//go:embed 0-spec 1-kit 2-web
//go:embed targets/web/entaxis-ui-surface-web.spec targets/web/entaxis-ui-kit-web.spec targets/web/entaxis-ui-styles.spec
//go:embed 3-web website/hello/index.spec
//go:embed studio/web/entaxis-ui-offline.spec studio/web/entaxis-ui-output.spec
//go:embed studio/analysis/entaxis-ui-discovery.spec studio/analysis/entaxis-ui-evolve.spec studio/analysis/entaxis-ui-history.spec studio/analysis/entaxis-ui-observations.spec
var library embed.FS

// Use the same explicit roots for publication, discovery and serving.
func engine(ctx context.Context, root, work, tool string, args []string) *exec.Cmd {
	cmd := exec.CommandContext(ctx, filepath.Join(root, "bin", "entaxis-"+tool), append([]string{"--no-stdlib"}, args...)...)
	cmd.Env = append(os.Environ(), "ENTAXIS_RUN_HOME="+filepath.Join(work, "run"))
	return cmd
}

func worldPaths(dir string, names ...string) []string {
	var args []string
	for _, name := range names {
		args = append(args, "-w", filepath.Join(dir, name))
	}
	return args
}

func catalogPaths(root string) []string {
	return worldPaths(filepath.Join(root, "systems/specs"), "std/html.spec", "pillars/information.spec", "pillars/logic.spec")
}

//go:embed CLI.txt
var help string

// The packaged launcher pins its adjacent, precompiled Entaxis program.
// A source build runs the same entries straight from the embedded specification.
var hostDigest string

type commandHost struct{ root, work string }

func (h commandHost) call(entry string, inputs ...any) ([]byte, error) {
	var cmd *exec.Cmd
	prefix := ""
	if hostDigest == "" {
		cmd = isolatedSystems(h.root, h.work, "-w", filepath.Join(h.work, "sdk/3-web/entaxis-ui-command.spec"),
			"run", "--system", "entaxis-ui-command/Commands", "--entry", entry, "--execute")
		prefix = "--arg="
	} else {
		self, err := os.Executable()
		if err != nil {
			return nil, err
		}
		path := filepath.Join(filepath.Dir(self), "entaxis-ui-host")
		file, err := os.Open(path)
		if err != nil {
			return nil, err
		}
		defer file.Close()
		hash := sha256.New()
		if _, err := io.Copy(hash, file); err != nil {
			return nil, err
		}
		if fmt.Sprintf("%x", hash.Sum(nil)) != hostDigest {
			return nil, errors.New("entaxis-ui-host checksum mismatch")
		}
		// An upgrade may replace the pathname between verification and exec.
		cmd = exec.Command("/proc/self/fd/3", entry)
		cmd.ExtraFiles = []*os.File{file}
		cmd.Env = []string{}
	}
	for _, v := range inputs {
		cmd.Args = append(cmd.Args, prefix+fmt.Sprint(v))
	}
	data, err := cmd.Output()
	if exit, ok := err.(*exec.ExitError); ok && len(exit.Stderr) > 0 {
		reason := strings.TrimSpace(string(exit.Stderr))
		reason = strings.TrimPrefix(reason, "entaxis-ui-host "+entry+": ")
		return nil, errors.New(strings.TrimPrefix(reason, "entaxis-ui-host: "))
	}
	return data, err
}

type project struct {
	System, Scenario, Source, Effect   string
	PreviewSystem                      string `json:"preview_system"`
	PreviewScenario                    string `json:"preview_scenario"`
	Starter, Open, Forward, Playground bool
	Args                               []string
}

func release() (string, error) {
	if dir := os.Getenv("ENTAXIS_HOME"); dir != "" {
		return filepath.Abs(dir)
	}
	self, err := os.Executable()
	if err != nil {
		return "", err
	}
	base := filepath.Dir(filepath.Dir(self))
	if _, err := os.Stat(filepath.Join(base, "bin", "entaxis-realize")); err == nil {
		return base, nil
	}
	tool, err := exec.LookPath("entaxis-realize")
	if err != nil {
		return "", errors.New("set ENTAXIS_HOME to an unpacked Entaxis 0.7.0 release")
	}
	tool, err = filepath.EvalSymlinks(tool)
	if err != nil {
		return "", err
	}
	return filepath.Dir(filepath.Dir(tool)), nil
}

func manifestValue(s *string) string {
	if s == nil {
		return ""
	}
	return *s
}

func run(args []string) error {
	if len(args) == 0 || args[0] == "--help" || args[0] == "help" {
		fmt.Print(help)
		return nil
	}
	action, args := args[0], args[1:]
	dir := "."
	if len(args) > 0 && !strings.HasPrefix(args[0], "-") {
		dir, args = args[0], args[1:]
	}
	if action == "init" {
		if len(args) > 0 {
			return errors.New("usage: entaxis-ui init DIR")
		}
		if err := os.MkdirAll(dir, 0755); err != nil {
			return err
		}
		data, err := library.ReadFile("website/hello/index.spec")
		if err != nil {
			return err
		}
		return writeNew(filepath.Join(dir, "index.spec"), data)
	}
	flags := flag.NewFlagSet(action, flag.ContinueOnError)
	ui := flags.Bool("ui", false, "open the local developer tools")
	port := flags.Int("port", 0, "dev server port (default chosen by Entaxis)")
	noOpen := flags.Bool("no-open", false, "generate the runner without opening a browser")
	out := flags.String("out", "", "destination directory")
	page := flags.String("page", "index.html", "page path")
	system := flags.String("system", "", "package/System")
	scenario := flags.String("scenario", "", "scenario name")
	walks := flags.Int("walks", 20, "random walks")
	depth := flags.Int("depth", 4, "exploration depth")
	objective := flags.String("objective", "compact", "objective name")
	var params []string
	flags.Func("param", "key=value", func(s string) error {
		if k, _, ok := strings.Cut(s, "="); !ok || k == "" {
			return errors.New("expected key=value")
		}
		params = append(params, "--param", s)
		return nil
	})
	if err := flags.Parse(args); err != nil {
		return err
	}
	if flags.NArg() > 0 {
		return fmt.Errorf("unexpected argument %q", flags.Arg(0))
	}
	root, err := release()
	if err != nil {
		return err
	}
	if action == "dev" {
		// The native server scopes its source store to its working directory.
		if err := os.Chdir(dir); err != nil {
			return err
		}
		dir = "."
	}
	work, err := os.MkdirTemp("", "entaxis-ui-")
	if err != nil {
		return err
	}
	defer os.RemoveAll(work)
	work, err = filepath.Abs(work)
	if err != nil {
		return err
	}
	sdk := filepath.Join(work, "sdk")
	if err = os.CopyFS(sdk, library); err != nil {
		return err
	}
	host := commandHost{root, work}
	var app struct {
		System, Scenario       *string
		Flow, Journey, Preview string
		Playground             bool
	}
	configured := false
	if *system != "" || action != "optimize" && action != "hill-climb" {
		conf, err := os.ReadFile(filepath.Join(dir, "entaxis.ui.json"))
		if err == nil {
			if err = json.Unmarshal(conf, &app); err != nil {
				return err
			}
			configured = true
		} else if !errors.Is(err, fs.ErrNotExist) {
			return err
		}
	}
	_, indexErr := os.Stat(filepath.Join(dir, "index.spec"))
	data, err := host.call("plan", action, configured, !errors.Is(indexErr, fs.ErrNotExist),
		app.System != nil, manifestValue(app.System), app.Scenario != nil, manifestValue(app.Scenario),
		app.Flow, app.Journey, *system, *scenario,
		*ui, *noOpen, *port, *out != "", len(params) > 0, *objective, *depth, *walks)
	if err != nil {
		return err
	}
	p := project{Playground: app.Playground}
	if err = json.Unmarshal(data, &p); err != nil {
		return err
	}
	source := dir
	switch p.Source {
	case "index":
		if indexErr != nil {
			return indexErr
		}
		source = filepath.Join(dir, "index.spec")
	case "discover":
		p.System, err = runnerDefault(root, work, dir)
		if err != nil {
			return err
		}
		p.PreviewSystem = p.System
	case "none":
		source = ""
	case "project":
	default:
		return errors.New("invalid project source")
	}
	pkg, _, ok := strings.Cut(p.System, "/")
	if !ok || pkg == "" {
		return fmt.Errorf("expected package/System, got %q", p.System)
	}
	world := worldPaths(sdk, "0-spec", "1-kit", "2-web", "targets/web", "3-web/entaxis-ui-publication.spec")
	if p.Starter {
		theme := filepath.Join(dir, "theme.spec")
		if _, err := os.Stat(theme); errors.Is(err, fs.ErrNotExist) {
			theme = filepath.Join(sdk, "3-web", "defaults", "theme.spec")
		} else if err != nil {
			return err
		}
		world = append(world, "-w", filepath.Join(sdk, "3-web", "starter"), "-w", theme)
	}
	if source != "" {
		world = append(world, "-w", source)
	}
	world = append(world, catalogPaths(root)...)
	world = append(world, "--closure", pkg)
	invoke := func(tool string, args ...string) error {
		cmd := engine(context.Background(), root, work, tool, append(world, args...))
		cmd.Stderr = os.Stderr
		// Realize writes the artifact to --out and a separate status object to stdout.
		if tool == "systems" {
			cmd.Stdout = os.Stdout
		}
		return cmd.Run()
	}
	if p.Effect == "studio" {
		var live *liveProject
		if action == "dev" {
			live = &liveProject{System: p.PreviewSystem, Scenario: p.PreviewScenario, Preview: app.Preview, Port: *port}
		}
		return runUI(root, work, dir, *out, world, p, *scenario != "", p.Open, live)
	}
	if p.Forward {
		p.Args = append(p.Args, params...)
	}
	if p.Effect == "systems" {
		if action == "info" {
			fmt.Println(p.System, p.Scenario)
		}
		return invoke("systems", p.Args...)
	}
	dest := filepath.Join(work, "output.json")
	if err := invoke("realize", append(p.Args, "--out", dest)...); err != nil {
		return err
	}
	data, err = os.ReadFile(dest)
	if err != nil {
		return err
	}
	switch p.Effect {
	case "hill-climb":
		_, err = os.Stdout.Write(data)
		return err
	case "render", "tree", "build":
		var files map[string]json.RawMessage
		if err = json.Unmarshal(data, &files); err != nil {
			return err
		}
		if p.Effect != "tree" {
			if err := host.projectStyles(dir, dest, files); err != nil {
				return err
			}
		}
		if p.Effect == "build" {
			if p.Playground {
				if err := runtimeFiles(root, work, interpreter, nil, nil, files); err != nil {
					return err
				}
			}
			if *out == "" {
				*out = "build/site"
			}
			return host.publish(*out, dir, files)
		}
		value, ok := files[*page]
		if !ok {
			return fmt.Errorf("unknown page %q", *page)
		}
		if p.Effect == "tree" {
			_, err = os.Stdout.Write(value)
			return err
		}
		html, err := fileContent(*page, value)
		if err != nil {
			return err
		}
		_, err = fmt.Print(html)
		return err
	}
	return fmt.Errorf("unknown command %q, see entaxis-ui help", action)
}

func main() {
	if err := run(os.Args[1:]); err != nil && !errors.Is(err, flag.ErrHelp) {
		fmt.Fprintln(os.Stderr, "entaxis-ui:", err)
		os.Exit(1)
	}
}
