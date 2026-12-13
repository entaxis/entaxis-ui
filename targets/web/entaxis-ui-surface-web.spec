/// Browser projection for checked interactive surfaces.
package entaxis-ui-surface-web;

/// An application supplies only its registered bindings and field accessor. The result is a tree of
/// control descriptors. Rendering and state changes remain with their declared owners.
fn surface_module() -> String {
    "export function surfaceProjection(view,bind,field){\n  const locals=Object.create(null);\
        \n  function term(index,env=locals){\n    const \
        {op,symbol:s,args,keys,value}=view.terms[index];\n    const at=i=>term(args[i],env);\
        \n    switch(op){\n      case \"literal\":return value;\n      case \"missing\":return \
        undefined;\n      case \"reference\":return env[s];\n      case \"field\":return \
        field(at(0),s);\n      case \"slot\":return arg=>term(args[0],s?{...env,[s]:arg}:env);\
        \n      case \"list\":return args.map((_,i)=>at(i));\n      case \"if\":return \
        at(0)?at(1):at(2);\n      case \"not\":return !at(0);\n      case \"different\":return \
        at(0)!==at(1);\n      case \"fallback\":return at(0)??at(1);\n      case \"or\":return \
        at(0)||at(1);\n      case \"binding\":return bind(s,args.map((_,i)=>at(i)));\n      case \
        \"record\":case \"control\":{\n        const props={};\n        keys.forEach((name,i)=>\
        {\n          const input=at(i);\n          const \
        entries=name?[[name,input]]:Object.entries(input??{});\n          for(const [key,item] \
        of entries){\n            if([\"__proto__\",\"prototype\",\"constructor\"].includes(key\
        ))throw Error(\"Unsafe surface property\");\n            props[key]=item;\n          }\
        \n        });\n        if(op===\"record\")return props;\n        const \
        children=args.slice(keys.length).map(x=>term(x,env));\n        return \
        {kind:s,props,children};\n      }\n      default:throw Error(\"Unsupported surface \
        expression \"+op);\n    }\n  }\n  for(const b of view.bindings){\n    const \
        result=term(b.source);\n    b.names.forEach((name,i)=>locals[name]=b.names.length>1?res\
        ult[i]:result);\n  }\n  return term(view.root);\n}"
}

/// Web bindings for public field policies. The host can report invalid drafts before any write.
fn input_module() -> String {
    "\nexport function normalizedInput(rule,raw) {\n  const value=raw.trim()\n  if (!value) \
        return rule.required ? null : ''\n  if ([...value].length>rule.max || rule.pattern && \
        new RegExp(rule.pattern,'u').exec(value)?.[0]!==value) return null\n  return \
        (rule.prefix??'')+(rule.remove ? value.replace(new RegExp(rule.remove,'gu'),'') : \
        value)\n}\nexport function bindInput(input,rule) {\n  if (rule.required) \
        input.setAttribute('aria-required','true')\n  if (rule.example) \
        input.placeholder=rule.example\n  if (rule.mode) input.inputMode=rule.mode\n  if \
        (rule.mode==='tel') input.type='tel'\n  if (rule.component) \
        input.dataset.component=rule.component\n}\n"
}
