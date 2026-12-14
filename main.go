// Command entaxis-ui locates the release and passes a project's declared entry points
// to the Entaxis compiler. All view, projection and search semantics live in .spec files.
package main

import (
	"context"
	"embed"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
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

const help = `entaxis-ui COMMAND [PROJECT] [OPTIONS]

  init DIR                 Create an editable index.spec
  build                    Compile HTML, CSS and assets into --out DIR (default build/site)
  render                   Print HTML for --page (default index.html)
  tree                     Print the checked page tree for --page
  info                     List the entry point and packages it requires
  test                     Test the publication scenario only
  dev --ui                 Open the app and scenario tools with live .spec reload
                           Use --port N for a fixed loopback port
  test . --ui              Open the offline scenario runner for the project's flow
                           Add --no-open to print the path without opening a browser
                           --out DIR writes a private copy including the model
  simulate                 Run the project's scenario and print its trace
  derive                   Derive scenarios from the declared model
  random-walk              Explore transitions and run --walks random walks
  optimize                 Search the grid objective with Entaxis
  hill-climb               Print the grid search trace and chosen layout

PROJECT defaults to the current directory. Use --system and --scenario to select
another entry point, --param key=value for simulation and layout experiments.
Use ENTAXIS_HOME to select an unpacked Entaxis 0.7.0 release.
`

type project struct {
	System     string
	Scenario   string
	Flow       string
	Journey    string
	Preview    string
	Playground bool
}

type parameters []string

func (p *parameters) String() string { return strings.Join(*p, " ") }
func (p *parameters) Set(v string) error {
	if k, _, ok := strings.Cut(v, "="); !ok || k == "" {
		return errors.New("expected key=value")
	}
	*p = append(*p, "--param", v)
	return nil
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
	var params parameters
	flags.Var(&params, "param", "key=value")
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
		if *port < 0 || *port > 65535 || *out != "" {
			return errors.New("usage: dev [PROJECT] --ui [--port 0..65535] [--no-open]")
		}
		// The native server scopes its source store to its working directory.
		if err := os.Chdir(dir); err != nil {
			return err
		}
		dir = "."
		*noOpen = *noOpen || !*ui
		*ui = true
	} else if *ui && action != "test" || *noOpen && !*ui || *port != 0 {
		return errors.New("use dev --ui or test . --ui [--no-open]")
	}
	if *ui && len(params) != 0 {
		return errors.New("the runner uses the parameters in each scenario's given block")
	}
	if !*ui && *out == "" {
		*out = "build/site"
	}
	standalone := false
	p := project{System: "entaxis-ui-starter/Site", Scenario: "publish"}
	source := filepath.Join(dir, "index.spec")
	fit := action == "optimize" || action == "hill-climb"
	if fit && *system == "" {
		p.System, p.Scenario, source = "entaxis-ui-fitting/Fit", "climb", ""
	} else {
		conf, err := os.ReadFile(filepath.Join(dir, "entaxis.ui.json"))
		if err == nil {
			if err = json.Unmarshal(conf, &p); err != nil {
				return err
			}
			source = dir
		} else if !errors.Is(err, fs.ErrNotExist) {
			return err
		}
		if *ui && *system != "" && *system != "entaxis-ui-starter/Site" {
			source = dir
		}
		if _, err = os.Stat(source); err != nil {
			if !*ui || *system != "" || !errors.Is(err, fs.ErrNotExist) {
				return err
			}
			standalone, source = true, dir
		}
	}
	var live *liveProject
	if action == "dev" {
		live = &liveProject{System: p.System, Scenario: p.Scenario, Preview: p.Preview, Port: *port}
	}
	if (*ui || action == "simulate" || action == "derive" || action == "random-walk") && p.Flow != "" {
		p.System, p.Scenario = p.Flow, p.Journey
	}
	if *system != "" {
		if *ui && *system != p.System {
			p.Scenario = ""
		}
		p.System = *system
	}
	if *scenario != "" {
		p.Scenario = *scenario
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
	if standalone {
		p.System, err = runnerDefault(root, work, dir)
		if err != nil {
			return err
		}
		p.Scenario = *scenario
	}
	if live != nil && (standalone || (live.System == "entaxis-ui-starter/Site" && p.System != live.System)) {
		live.System, live.Scenario = p.System, ""
	}
	pkg, _, ok := strings.Cut(p.System, "/")
	if !ok || pkg == "" {
		return fmt.Errorf("expected package/System, got %q", p.System)
	}
	world := worldPaths(sdk, "0-spec", "1-kit", "2-web", "targets/web", "3-web/entaxis-ui-publication.spec")
	if pkg == "entaxis-ui-starter" {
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
	sim := func(field string) ([]byte, error) {
		dest := filepath.Join(work, "output.json")
		argv := []string{"simulate", "--system", p.System, "--scenario", p.Scenario, "--field", field, "--as", "json", "--out", dest}
		if err := invoke("realize", append(argv, params...)...); err != nil {
			return nil, err
		}
		return os.ReadFile(dest)
	}
	switch action {
	case "info":
		fmt.Println(p.System, p.Scenario)
		return invoke("systems", "query", "package | select it.name", "--lines")
	case "test", "dev":
		if *ui {
			return runUI(root, work, dir, *out, world, p, *scenario != "", !*noOpen, live)
		}
		return invoke("systems", append([]string{"test", "--system", p.System, "--scenario", p.Scenario}, params...)...)
	case "simulate":
		return invoke("systems", append([]string{"simulate", p.System, p.Scenario, "--trace"}, params...)...)
	case "derive", "random-walk":
		if *depth < 1 || *depth > 32 || *walks < 1 || *walks > 10000 {
			return errors.New("use depth 1..32 and walks 1..10000")
		}
		if action == "derive" {
			return invoke("systems", "derive-suite", p.System, "--depth", fmt.Sprint(*depth))
		}
		return invoke("systems", "explore", p.System, "--depth", fmt.Sprint(*depth), "--random", fmt.Sprint(*walks))
	case "optimize":
		return invoke("systems", append([]string{"optimize", p.System, *objective}, params...)...)
	case "hill-climb":
		data, err := sim("report")
		if err != nil {
			return err
		}
		_, err = os.Stdout.Write(data)
		return err
	case "render", "tree", "build":
		field := "files"
		if action == "tree" {
			field = "trees"
		}
		data, err := sim(field)
		if err != nil {
			return err
		}
		var files map[string]json.RawMessage
		if err = json.Unmarshal(data, &files); err != nil {
			return err
		}
		if action != "tree" {
			if err := projectStyles(dir, files); err != nil {
				return err
			}
		}
		if action == "build" {
			if p.Playground {
				if err := runtimeFiles(root, work, interpreter, nil, nil, files); err != nil {
					return err
				}
			}
			return publish(*out, dir, files)
		}
		value, ok := files[*page]
		if !ok {
			return fmt.Errorf("unknown page %q", *page)
		}
		if action == "tree" {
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
