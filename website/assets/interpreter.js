// Keep the Entaxis page ABI in one place. A worker owns the module and its checked worlds.
// The self-contained worker source and embedded gzip also work from a file URL.
// The standalone browser driver uses the same interpreter without a DOM worker.
globalThis.entaxisInterpreter = function interpreter() {
    const encoder = new TextEncoder(), decoder = new TextDecoder();
    let module;
    async function load(base64) {
      const compressed = Uint8Array.from(atob(base64), c => c.charCodeAt(0));
      const stream = new ReadableStream({
        start(sink) { sink.enqueue(compressed); sink.close(); }
      }).pipeThrough(new DecompressionStream("gzip"));
      module = await WebAssembly.compile(await new Response(stream).arrayBuffer());
    }
    const instance = () => new WebAssembly.Instance(module, {}).exports;
    function evaluate(request, api = instance()) {
      const bytes = encoder.encode(JSON.stringify(request));
      const ptr = api.alloc(bytes.length);
      if (!ptr) throw Error("The compiler ran out of memory.");
      let at = 0, size = 0;
      try {
        new Uint8Array(api.memory.buffer, ptr, bytes.length).set(bytes);
        at = api.call(ptr, bytes.length);
        if (!at) throw Error("The compiler returned no output.");
        size = new DataView(api.memory.buffer).getUint32(at, true);
        if (size > 4 * 1024 * 1024) throw Error("The preview exceeds 4 MB. Try a smaller example.");
        return JSON.parse(decoder.decode(new Uint8Array(api.memory.buffer, at + 4, size)));
      } finally {
        api.free(ptr, bytes.length);
        if (at) api.free(at, size + 4);
      }
    }
    return { load, instance, evaluate };
};

globalThis.entaxisWorker = function entaxisWorker(body) {
  const source = "(" + body.toString() + ")((" + globalThis.entaxisInterpreter.toString() + ")())";
  const url = URL.createObjectURL(new Blob([source], { type: "text/javascript" }));
  try { return new Worker(url); }
  finally { URL.revokeObjectURL(url); }
};
