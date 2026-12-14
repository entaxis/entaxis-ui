package main

import (
	"bufio"
	"context"
	"fmt"
	"os"
	"os/signal"
	"strings"
	"syscall"
)

type liveProject struct {
	System   string `json:"system"`
	Scenario string `json:"scenario"`
	Preview  string `json:"preview,omitempty"`
}

// Entaxis serves the developer application and watches the selected world.
// Its event stream drives the browser. The CLI only owns the child lifetime.
func serve(root, work string, args []string, open bool) error {
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	cmd := engine(ctx, root, work, "systems", args)
	log, err := cmd.StderrPipe()
	if err != nil {
		return err
	}
	if err = cmd.Start(); err != nil {
		return err
	}
	lines := bufio.NewScanner(log)
	for lines.Scan() {
		line := lines.Text()
		if address, ok := strings.CutPrefix(line, "world model at http://127.0.0.1:"); ok {
			link := "http://127.0.0.1:" + strings.TrimSuffix(address, "/") + "/site/index.html"
			fmt.Println(link)
			if open {
				openRunner(link)
			}
		} else {
			fmt.Fprintln(os.Stderr, line)
		}
	}
	if lines.Err() != nil {
		stop()
		_ = cmd.Wait()
		return lines.Err()
	}
	err = cmd.Wait()
	if ctx.Err() != nil {
		return nil
	}
	return err
}
