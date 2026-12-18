;; The synthetic program of the run-host fixtures (records/run-host-design.md
;; §9.2, B1): a boundary module of entaxis-wasm/1, modelled on entaxis-host's
;; T2 module echo.wat. It writes `starting` on standard error, the
;; environment's NAME and the address it listens on on standard output, then
;; answers every request on the listener `api` with the record of its target
;; and of the POSTs it took so far, `{"target":"<target>","posts":<n>}`, the
;; Echo of transport.spec, writing the target and the body on standard output,
;; until `http_accept` answers a failure, `stopped` after the page's Stop; then
;; it writes `stopped` and returns, status 0. The count is the run's state, which
;; two actors of one page share and a new start sets back to 0.
;;
;; Memory: texts from 16, the result area at 1024 (7 slots), http_respond's at
;; 1100, the answer built at 2048, the digits at 1200, the heap from 8192.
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
  (data (i32.const 64) "{\"target\":\"")
  (data (i32.const 104) "\n")
  (data (i32.const 112) " ")
  (data (i32.const 128) "}")
  (data (i32.const 136) "stopped\n")
  (data (i32.const 160) "\",\"posts\":")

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

  ;; The decimal digits of $v at $p, answered with their count.
  (func $digits (param $v i32) (param $p i32) (result i32)
    (local $n i32)
    (local $i i32)
    (local $t i32)
    ;; Written backwards from 1215, then copied to $p.
    (local.set $i (i32.const 1216))
    (loop $more
      (local.set $i (i32.sub (local.get $i) (i32.const 1)))
      (i32.store8 (local.get $i) (i32.add (i32.const 48) (i32.rem_u (local.get $v) (i32.const 10))))
      (local.set $v (i32.div_u (local.get $v) (i32.const 10)))
      (br_if $more (i32.ne (local.get $v) (i32.const 0))))
    (local.set $n (i32.sub (i32.const 1216) (local.get $i)))
    (memory.copy (local.get $p) (local.get $i) (local.get $n))
    (local.get $n))

  (func (export "_start")
    (local $listener i64)
    (local $n i32)
    (local $at i32)
    (local $posts i32)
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
        ;; A POST counts: its method is the four bytes "POST".
        (if (i32.and
              (i32.eq (call $len (i32.const 1032)) (i32.const 4))
              (i32.eq (i32.load (call $addr (i32.const 1032))) (i32.const 0x54534f50)))
          (then (local.set $posts (i32.add (local.get $posts) (i32.const 1)))))
        ;; The answer: the prefix, the target, the count, the end.
        (local.set $n (call $len (i32.const 1040)))
        (memory.copy (i32.const 2048) (i32.const 64) (i32.const 11))
        (memory.copy (i32.const 2059) (call $addr (i32.const 1040)) (local.get $n))
        (local.set $at (i32.add (i32.const 2059) (local.get $n)))
        (memory.copy (local.get $at) (i32.const 160) (i32.const 10))
        (local.set $at (i32.add (local.get $at) (i32.const 10)))
        (local.set $at (i32.add (local.get $at) (call $digits (local.get $posts) (local.get $at))))
        (memory.copy (local.get $at) (i32.const 128) (i32.const 1))
        (local.set $at (i32.add (local.get $at) (i32.const 1)))
        (call $respond
          (i64.load (i32.const 1024)) (i64.const 200) (i32.const 0) (i32.const 0)
          (i32.const 2048) (i32.sub (local.get $at) (i32.const 2048)) (i32.const 1100))
        (br $next)))
    (call $stdout (i32.const 136) (i32.const 8))))
