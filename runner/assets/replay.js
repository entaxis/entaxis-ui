// entaxisWorker serializes this whole function. The checked world stays in one WASM instance.
globalThis.replayWorker = function replayWorker({load,instance,evaluate}) {
  const check = (ok,message) => { if (!ok) throw Error(message) }
  const indexOf = (i,n) => Number.isSafeInteger(i) && i>=0 && i<n
  const object = v => v!==null && typeof v==="object" && !Array.isArray(v)
  const same = (a,b) => a===b || (a!==null && b!==null && typeof a==="object" &&
    typeof b==="object" && Array.isArray(a)===Array.isArray(b) &&
    Object.keys(a).length===Object.keys(b).length &&
    Object.keys(a).every(k=>Object.hasOwn(b,k) && same(a[k],b[k])))

  // The graph uses [from,to,action] triples and dictionary-coded state columns.
  // Follow real commands only. A refusal is observable in Core even without a graph edge.
  function decode({states,fields,actions,edges}) {
    const n=states.count, start=states.init[0]
    check(Number.isSafeInteger(n) && states.init.length===1 && indexOf(start,n),
      "Expected a graph with one initial state")
    check(new Set(fields.map(f=>f.name)).size===fields.length &&
      fields.every(f=>f.of.length===n && f.of.every(i=>indexOf(i,f.values.length))),
      "Invalid graph state columns")
    const matches = (id,state) => object(state) && Object.keys(state).length===fields.length &&
      fields.every(f=>Object.hasOwn(state,f.name) && same(f.values[f.of[id]],state[f.name]))
    const commands=actions.map((a,i)=>i).filter(i=>!["(idle)","(deadlock)"].includes(actions[i].do))
    const actionOf = step => commands.find(i=>actions[i].do===step.do &&
      same(actions[i].input ?? {},step.input ?? {}))
    check(commands.length && commands.every(i=>typeof actions[i].do==="string" && actionOf(actions[i])===i),
      "Missing or ambiguous graph commands")
    const next=Array.from({length:n},()=>new Map())
    check(Array.isArray(edges) && edges.length%3===0,"Incomplete graph edge")
    for (let i=0;i<edges.length;i+=3) {
      const from=edges[i], to=edges[i+1], a=edges[i+2]
      check(indexOf(from,n) && indexOf(to,n) && indexOf(a,actions.length),"Invalid graph edge")
      if (!commands.includes(a)) continue
      check(!next[from].has(a) || next[from].get(a)===to,"Ambiguous command transition")
      next[from].set(a,to)
    }
    // Breadth first from the actual initial state. Store one predecessor per state.
    const parent=new Int32Array(n).fill(-1), via=new Int32Array(n), queue=[start]
    parent[start]=start
    for (const here of queue) for (const [a,to] of next[here]) {
      if (parent[to]!==-1) continue
      parent[to]=here
      via[to]=a
      queue.push(to)
    }
    check(queue.length===n,"Graph contains unreachable states")
    function prefix(id) {
      const path=[]
      for (let i=id;i!==start;i=parent[i]) path.push(via[i])
      return path.reverse()
    }
    return {start,matches,next,commands,actionOf,prefix}
  }

  self.onmessage = async ({data}) => {
    try {
      const {wasm,system,files,graph,scenarios=[],mode,index,indices,action}=data
      check(["state","edge","scenario","matrix"].includes(mode),"Unknown replay mode")
      const {states,actions,edges}=graph
      const {start,matches,next,commands,actionOf,prefix}=decode(graph)
      const limit=mode==="scenario" ? scenarios.length : mode==="edge" ? edges.length/3 : states.count
      // Edge indices always address triples in the original graph, including any gaps from idle.
      const eligible=i=>mode!=="edge" || commands.includes(edges[i*3+2])
      const ids=indices!==undefined ? indices : index!==undefined ? [index] :
        Array.from({length:limit},(_,i)=>i).filter(eligible)
      check(!(indices!==undefined && index!==undefined) && Array.isArray(ids) && ids.length &&
        new Set(ids).size===ids.length && ids.every(i=>indexOf(i,limit) && eligible(i)),"Invalid replay selection")
      check(action===undefined || mode==="matrix" && commands.includes(action),"Invalid matrix command")
      const columns=mode!=="matrix" ? [null] : action===undefined ? commands : [action]
      const total=ids.length*columns.length
      const counts={done:0,total,passed:0,failed:0,refused:0}
      const progress=()=>self.postMessage({type:"progress",...counts})
      progress()
      await load(wasm)
      const api=instance()
      const app=(steps,source)=>evaluate({op:"app",system,files:source,steps,asks:[]},api)
      const initial=app([],files)
      check(initial.system===system && matches(start,initial.state),"Initial state differs from Core")
      const checked=new Set([start])
      const cases=[], refusals=[]

      // Derived examples carry exact outcome and refusal names. Use them as an independent
      // check on matching matrix cells as well as when the example itself is selected.
      const witnesses=new Map()
      if (mode==="matrix") for (const scenario of scenarios) {
        let id=start
        for (const step of scenario.steps) {
          const a=actionOf(step)
          if (a===undefined || id===undefined) break
          const key=id+":"+a
          if (!witnesses.has(key)) witnesses.set(key,[])
          witnesses.get(key).push(step)
          if (!step.refused) id=next[id].get(a)
        }
      }

      function play(i,cell) {
        const scenario=mode==="scenario" ? scenarios[i] : null
        const edge=mode==="edge" ? edges.slice(i*3,i*3+3) : null
        const path=scenario ? scenario.steps.map(actionOf) : prefix(edge ? edge[0] : i)
        if (edge) path.push(edge[2])
        if (cell!==null) path.push(cell)
        const name=edge ? "Edge "+i+" · "+edge[0]+" → "+edge[1]+" · "+
          [actions[edge[2]].do,...Object.values(actions[edge[2]].input??{})].join(" ") :
          scenario?.name ?? ("State "+i+(cell===null ? "" : " · "+actions[cell].do))
        const steps=[]
        let id=start, run, failure=null
        try {
          check(path.every(a=>a!==undefined),"Witness command missing from graph")
          const input=path.map(a=>({do:actions[a].do,input:actions[a].input}))
          run=input.length ? app(input) : initial
          check(run.system===system && run.steps?.length===input.length,"Incomplete Core execution")
          for (let j=0;j<input.length;j++) {
            const a=path[j], echo=run.steps[j], record=echo.records?.[0]
            const label="Step "+(j+1)+": "
            check(echo.do===input[j].do && same(echo.input ?? {},input[j].input ?? {}) &&
              echo.records?.length===1 && record?.do===echo.do &&
              typeof record.accepted==="boolean" && !record.error,label+"invalid Core command record")
            const accepted=record.accepted, reason=record.refused?.refused ?? null
            const to=next[id].get(a), target=accepted ? to ?? null : id
            steps.push({do:echo.do,input:echo.input ?? {},source:id,action:a,target,accepted,
              reason,guard:record.refused?.guard ?? null})
            check(accepted ? !record.refused : typeof reason==="string" && reason && !record.refused.problems,
              label+"invalid command outcome")
            if (!accepted && (cell===null || j===input.length-1)) {
              counts.refused++
              if (cell!==null) refusals.push({source:id,action:a,reason})
            }
            check(accepted===(to!==undefined),label+(accepted ? "accepted command absent from graph" :
              "Core refused a graph transition"))
            if (edge && j===input.length-1)
              check(accepted && id===edge[0] && target===edge[1],label+"wrong graph transition")
            const expected=scenario ? [scenario.steps[j]] : witnesses.get(id+":"+a) ?? []
            for (const step of expected) {
              check(accepted===!(step.refused ?? false),label+"outcome differs from witness")
              check(accepted || step.reason===reason,label+"refusal reason differs from witness")
            }
            id=target
            // app reports a final state. A later reset must not hide a wrong intermediate state.
            if (j===input.length-1) {
              check(matches(id,run.state),label+"final state differs from graph")
            } else if (scenario || !checked.has(id)) {
              check(matches(id,app(input.slice(0,j+1)).state),label+"state differs from graph")
            }
            if (!scenario && (mode==="state" || j<input.length-1)) checked.add(id)
          }
        } catch (error) {
          failure=error.message
        }
        counts.done++
        counts[failure ? "failed" : "passed"]++
        // Keep failure slots independent of successes in large edge batches. A single
        // selection always yields its complete trace, including a return to the initial state.
        if (mode==="edge" ? (failure ? counts.failed : counts.passed)<=50 :
            cell===null || total===1 || failure && cases.length<50) {
          const last=steps.at(-1)
          cases.push({name,index:i,source:edge ? edge[0] : cell===null ? last?.source ?? start : i,
            action:edge?.[2] ?? cell ?? last?.action ?? null,target:last ? last.target : start,
            ok:!failure,steps,measures:run?.measures ?? {},state:run?.state ?? null,failure})
        }
        if (counts.done===total || counts.done%Math.ceil(total/100)===0) progress()
      }
      for (const id of ids) for (const column of columns) play(id,column)
      self.postMessage({type:"result",mode,...counts,cases,refusals,wasmBytes:api.memory.buffer.byteLength})
    } catch (error) {
      self.postMessage({type:"error",message:error.message})
    }
  }
}
