"use strict";
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const assert = require("node:assert/strict");
const read = p => fs.readFileSync(path.join(__dirname, p),"utf8").replaceAll("\r","");
const {MODEL,MTU} = vm.runInNewContext(read("model.js")+read("engine.js")+"\n;({MODEL,MTU})");
const rows = name => read("../results/"+name+".tsv").trimEnd().split("\n").slice(1);
const cases = rows("inputs");
const expected = rows("baseline");
let count = 0;
for (const line of cases) {
  const [id,input] = line.split("\t");
  if (id.startsWith("slide_")) assert.equal(MTU.encode(MODEL.slide225,id.slice(6).replace("empty","")).input,input);
  const {stops} = MTU.run(input,20);
  for (const f of stops) {
    assert.equal(id+"\t"+MTU.tsvRow(f),expected[count++]);
    assert.equal(MTU.content(f.tapes[0]),input);
    assert.equal(f.heads[2],0);
    assert.equal(f.heads[3],f.step);
    if (f.phase === "READY") assert.match(f.read[0],/[re]/);
  }
}
assert.equal(count,expected.length);
const recovery = MTU.run(MTU.encode(MODEL.recovery,"0").input);
assert.deepEqual(Array.from(recovery.stops, f => MTU.tsvRow(f).split("\t").slice(0,-1).join("\t")),
  rows("recovery").filter(row=>row.startsWith("direct\t")).map(row=>row.slice(7)));
assert.throws(()=>MTU.encode(MODEL.slide225,"00B"));
assert.throws(()=>MTU.encode({...MODEL.slide225,rules:[...MODEL.slide225.rules,MODEL.slide225.rules[0]]},""));
assert.throws(()=>MTU.encode({...MODEL.slide225,rules:[["q3","0","0","S","q1"]]},""));
assert.equal(MTU.run("i1p0Nr0c11S0Ne").stops.at(-1).phase,"READY");
assert.equal(MTU.run("i1p0Nr0c11S0Ne").stops.at(-1).step,64);
console.log(cases.length,"casos,",count,"observaciones idénticas y prueba de recuperación correcta.");
