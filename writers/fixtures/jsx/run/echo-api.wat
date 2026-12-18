;; The synthetic program of the run-host fixtures (records/run-host-design.md
;; §9.2, B1): a boundary module of entaxis-wasm/1, modelled on entaxis-host's
;; T2 module echo.wat. It writes `starting` on standard error, the
;; environment's NAME and the address it listens on on standard output, then
;; answers every request on the listener `api` with the tagged text of its
;; target, `{"kind":"text","value":"<target>"}`, writing the target and the
;; body on standard output, until `http_accept` answers a failure, `stopped`
;; after the page's Stop; then it writes `stopped` and returns, status 0.
;;
;; Memory: texts from 16, the result area at 1024 (7 slots), http_respond's at
;; 1100, the answer built at 2048, the heap from 8192.
(module
  (@custom "entaxis.abi" "entaxis-wasm/1")
  (@custom "entaxis.requires" "{\"stdio\":{},\"process\":{\"envNames\":[\"NAME\"]},\"httpIn\":{\"listeners\":[\"api\"]}}")
  (import "entaxis/boundary" "stdout" (func $stdout (param i32 i32)))
  (import "entaxis/boundary" "stderr" (func $stderr (param i32 i32)))
  (import "entaxis/boundary" "env" (func $env (param i32 i32 i32)))
  (import "entaxis/boundary" "http_listen" (func $listen (param i32 i32 i32)))
  (import "entaxis/boundary" "http_accept" (func $accept (param i64 i32)))
  (import "entaxis/boundary" "http_respond" (func $respond (param i64 i64 i32 i32 i32 i32 i32)))
  (memory (export "memory") 2)
  (global $heap (mut i32) (i32.const 8192))
  (global (export "entaxis_heap_base") i32 (i32.const 8192))
  (data (i32.const 16) "starting\n")
  (data (i32.const 32) "NAME")
  (data (i32.const 48) "api")
  (data (i32.const 64) "{\"kind\":\"text\",\"value\":\"")
  (data (i32.const 96) "\"}")
  (data (i32.const 104) "\n")
  (data (i32.const 112) " ")
  (data (i32.const 120) "stopped\n")

  ;; A bump allocator that grows the memory by whole pages when the next
  ;; block passes its end; nothing is freed, so a long run grows its memory.
  (func (export "entaxis_alloc") (param $len i32) (result i32)
    (local $p i32)
    (local $end i32)
    (local.set $p (global.get $heap))
    (local.set $end (i32.add (local.get $p) (local.get $len)))
    (if (i32.gt_u (local.get $end) (i32.mul (memory.size) (i32.const 65536)))
      (then
        (drop (memory.grow
          (i32.sub
            (i32.div_u (i32.add (local.get $end) (i32.const 65535)) (i32.const 65536))
            (memory.size))))))
    (global.set $heap (local.get $end))
    (local.get $p))

  ;; A slot's address and length.
  (func $addr (param $slot i32) (result i32) (i32.load (local.get $slot)))
  (func $len (param $slot i32) (result i32) (i32.load (i32.add (local.get $slot) (i32.const 4))))

  (func $line (param $p i32) (param $n i32)
    (call $stdout (local.get $p) (local.get $n))
    (call $stdout (i32.const 104) (i32.const 1)))

  (func (export "_start")
    (local $listener i64)
    (local $n i32)
    (call $stderr (i32.const 16) (i32.const 9))
    (call $env (i32.const 32) (i32.const 4) (i32.const 1024))
    (call $line (call $addr (i32.const 1024)) (call $len (i32.const 1024)))
    (call $listen (i32.const 48) (i32.const 3) (i32.const 1024))
    (local.set $listener (i64.load (i32.const 1024)))
    (call $line (call $addr (i32.const 1032)) (call $len (i32.const 1032)))
    (block $done
      (loop $next
        (call $accept (local.get $listener) (i32.const 1024))
        (br_if $done (i32.ne (call $len (i32.const 1064)) (i32.const 0)))
        ;; The target and the body on standard output.
        (call $stdout (call $addr (i32.const 1040)) (call $len (i32.const 1040)))
        (call $stdout (i32.const 112) (i32.const 1))
        (call $line (call $addr (i32.const 1056)) (call $len (i32.const 1056)))
        ;; The answer: the prefix, the target, the suffix.
        (local.set $n (call $len (i32.const 1040)))
        (memory.copy (i32.const 2048) (i32.const 64) (i32.const 24))
        (memory.copy (i32.const 2072) (call $addr (i32.const 1040)) (local.get $n))
        (memory.copy (i32.add (i32.const 2072) (local.get $n)) (i32.const 96) (i32.const 2))
        (call $respond
          (i64.load (i32.const 1024)) (i64.const 200) (i32.const 0) (i32.const 0)
          (i32.const 2048) (i32.add (local.get $n) (i32.const 26)) (i32.const 1100))
        (br $next)))
    (call $stdout (i32.const 120) (i32.const 8))))
