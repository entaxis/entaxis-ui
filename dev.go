package main

import (
	"bufio"
	"bytes"
	"compress/gzip"
	"context"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"strings"
	"syscall"
	"time"
)

type liveProject struct {
	System   string `json:"system"`
	Scenario string `json:"scenario"`
	Preview  string `json:"preview,omitempty"`
}

// serveLocalReview serves a local static review or UI directory on loopback 127.0.0.1 with the
// embedded zero-import spec_sim_web.wasm and spec-sim-web.js runtime — zero Zig or legacy
// entaxis-systems dependency required (#57b).
func serveLocalReview(dir string, port int, open bool) error {
	absDir, err := filepath.Abs(dir)
	if err != nil {
		return err
	}
	gz, err := gzip.NewReader(bytes.NewReader(interpreter))
	if err != nil {
		return fmt.Errorf("decompress spec_sim_web.wasm.gz: %w", err)
	}
	wasmBytes, err := io.ReadAll(gz)
	_ = gz.Close()
	if err != nil {
		return fmt.Errorf("read spec_sim_web.wasm: %w", err)
	}

	mux := http.NewServeMux()
	mux.HandleFunc("/runtime/spec_sim_web.wasm", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/wasm")
		w.Header().Set("Cache-Control", "no-store")
		_, _ = w.Write(wasmBytes)
	})
	mux.HandleFunc("/runtime/spec-sim-web.js", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/javascript; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		_, _ = w.Write(simWebLoader)
	})
	mux.HandleFunc("/_review.json", func(w http.ResponseWriter, r *http.Request) {
		data, err := os.ReadFile(filepath.Join(absDir, "build", "static-review.json"))
		if err != nil {
			http.Error(w, "static-review.json not found", http.StatusNotFound)
			return
		}
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		_, _ = w.Write(data)
	})
	mux.Handle("/", http.FileServer(http.Dir(absDir)))

	addr := fmt.Sprintf("127.0.0.1:%d", port)
	ln, err := net.Listen("tcp", addr)
	if err != nil {
		return err
	}
	link := "http://" + ln.Addr().String() + "/"
	fmt.Println(link)
	if open {
		openRunner(link)
	}

	srv := &http.Server{Handler: mux}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	go func() {
		<-ctx.Done()
		shutCtx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
		defer cancel()
		_ = srv.Shutdown(shutCtx)
	}()
	if err := srv.Serve(ln); err != nil && err != http.ErrServerClosed {
		return err
	}
	return nil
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
