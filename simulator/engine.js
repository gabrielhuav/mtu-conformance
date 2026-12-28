"use strict";
// Los scripts clásicos permiten abrir index.html desde file://.
const MTU = (() => {
  const table = new Map();
  MODEL.table.forEach(([from, to, read, write, move], i) => {
    if (!table.has(from)) table.set(from, []);
    table.get(from).push({id:i+1, to, read, write, move});
  });
  const boundaries = ["READY", "ACCEPT", "REJECT"];
  const delta = {L:-1, S:0, R:1};
  const symbol = (tape, head) => tape.get(head) ?? "";
  const sorted = tape => [...tape].sort(([a],[b]) => a-b);
  const content = tape => sorted(tape).map(([,v]) => v).join("");

  function encode(program, word) {
    const {states, start, finals, rules} = program ?? {};
    if (!Array.isArray(states) || !states.length || states.length > 32 ||
        !states.every(q => typeof q === "string" && q.trim() && q.length <= 18) ||
        new Set(states).size !== states.length)
      throw Error("Usa de 1 a 32 estados distintos con nombres de 1 a 18 caracteres.");
    if (!states.includes(start) || !Array.isArray(finals) || !finals.every(q => states.includes(q)) ||
        new Set(finals).size !== finals.length) throw Error("Revisa el estado inicial y los finales.");
    if (typeof word !== "string" || /[^01X]/.test(word) || word.length > 48)
      throw Error("La entrada admite hasta 48 símbolos de 0, 1 o X. Para ε deja el campo vacío.");
    if (!Array.isArray(rules)) throw Error("Falta la lista de reglas.");
    const width = Math.max(1, Math.ceil(Math.log2(states.length)));
    const code = q => states.indexOf(q).toString(2).padStart(width, "0");
    const tag = q => code(q) + (finals.includes(q) ? "A" : "N");
    let input = "i" + word + "p" + tag(start);
    const seen = new Set(), records = [];
    rules.forEach((rule, i) => {
      const err = msg => { throw Error("Regla " + (i+1) + ". " + msg); };
      if (!Array.isArray(rule) || rule.length !== 5) err("Se requieren cinco campos.");
      const [q,a,b,d,t] = rule;
      if (!states.includes(q) || !states.includes(t) || finals.includes(q))
        err("Estado desconocido o salida de un final.");
      if (![a,b].every(x => [..."01XB"].includes(x)) || ![..."LRS"].includes(d))
        err("Usa símbolos 0, 1, X o B y movimientos L, R o S.");
      const key = code(q) + a;
      if (seen.has(key)) err("Ya hay una regla para ese estado y símbolo.");
      seen.add(key);
      const text = "r" + code(q) + "c" + a + b + d + tag(t);
      records.push({offset:input.length, text});
      input += text;
    });
    return {input:input+"e", records, code};
  }

  function run(input, maxSteps=64, maxMicro=100000) {
    // Solo se clona una cinta si cambia su contenido. El origen de C2 es
    // la posición del primer dato tras borrar m, un lugar a la derecha.
    const first = new Map(Array.from(input, (s,i) => [i,s]));
    let tapes = [first, new Map(), new Map(), new Map()];
    let heads = [0,-1,0,0], phase = "INIT";
    const frames = [], stops = [];
    for (let micro=0; ; micro++) {
      const read = tapes.map((t,i) => symbol(t, heads[i]));
      const frame = {micro, phase, tapes, heads, read};
      frames.push(frame);
      if (boundaries.includes(phase)) {
        frame.state = content(tapes[2]);
        frame.trace = content(tapes[3]);
        frame.step = frame.trace.length;
        stops.push(frame);
        if (phase !== "READY" || frame.step >= maxSteps) break;
      }
      if (micro >= maxMicro) break;
      const matches = (table.get(phase) || []).filter(row =>
        row.read.every((s,i) => s === "~" || s === read[i]));
      if (matches.length !== 1) throw Error("Transición ausente o ambigua en " + phase);
      const row = frame.next = matches[0];
      tapes = tapes.map((t,i) => {
        const s = row.write[i];
        if (s === "~" || s === read[i]) return t;
        const copy = new Map(t);
        if (s) copy.set(heads[i], s);
        else copy.delete(heads[i]);
        return copy;
      });
      heads = heads.map((h,i) => h + delta[row.move[i]]);
      phase = row.to;
    }
    return {frames, stops};
  }

  function tsvRow(f) {
    const cells = sorted(f.tapes[1]).map(([i,v]) => i+":"+v).join(",");
    return [f.step, f.phase, f.state, f.heads[1], cells, f.trace, f.micro].join("\t");
  }
  return {encode, run, tsvRow, symbol, content};
})();
