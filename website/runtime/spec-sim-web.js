// Zero-dependency browser Web Worker loader for `spec_sim_web.wasm` (#10b).
// Replaces legacy Zig `entaxis_systems.wasm` with the native Rust `spec-sim` engine.

const encoder = new TextEncoder();
const decoder = new TextDecoder();

export async function loadSpecSimWeb(wasmSource) {
  const bytes =
    wasmSource instanceof Uint8Array || wasmSource instanceof ArrayBuffer
      ? wasmSource
      : await (await fetch(wasmSource)).arrayBuffer();
  const { instance } = await WebAssembly.instantiate(bytes, {});
  const ex = instance.exports;

  function writeUtf8(str) {
    const data = encoder.encode(str);
    const ptr = ex.alloc(data.length);
    new Uint8Array(ex.memory.buffer, ptr, data.length).set(data);
    return [ptr, data.length];
  }

  function readResult() {
    const ptr = ex.result_ptr();
    const len = ex.result_len();
    return decoder.decode(new Uint8Array(ex.memory.buffer, ptr, len));
  }

  function call2(fn, a, b) {
    const [p1, l1] = writeUtf8(a);
    const [p2, l2] = writeUtf8(b);
    try {
      const rc = fn(p1, l1, p2, l2);
      const text = readResult();
      if (rc !== 0) {
        throw new Error(text);
      }
      return JSON.parse(text);
    } finally {
      ex.dealloc(p1, l1);
      ex.dealloc(p2, l2);
    }
  }

  function call3(fn, a, b, c) {
    const [p1, l1] = writeUtf8(a);
    const [p2, l2] = writeUtf8(b);
    const [p3, l3] = writeUtf8(c);
    try {
      const rc = fn(p1, l1, p2, l2, p3, l3);
      const text = readResult();
      if (rc !== 0) {
        throw new Error(text);
      }
      return JSON.parse(text);
    } finally {
      ex.dealloc(p1, l1);
      ex.dealloc(p2, l2);
      ex.dealloc(p3, l3);
    }
  }

  return {
    version() {
      ex.version();
      return readResult();
    },
    describeSystem(modelJson, system) {
      const m = typeof modelJson === "string" ? modelJson : JSON.stringify(modelJson);
      return call2(ex.describe_system, m, system);
    },
    runMemberTimeline(modelJson, system, scenario) {
      const m = typeof modelJson === "string" ? modelJson : JSON.stringify(modelJson);
      return call3(ex.run_member_timeline, m, system, scenario);
    },
    runSession(modelJson, system, session) {
      const m = typeof modelJson === "string" ? modelJson : JSON.stringify(modelJson);
      const s = typeof session === "string" ? session : JSON.stringify(session);
      return call3(ex.run_session, m, system, s);
    },
  };
}
