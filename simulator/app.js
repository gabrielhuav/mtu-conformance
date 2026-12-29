"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const put = (id,text) => { $(id).textContent=text; };
  function add(parent,tag,text,cls="") {
    const node=document.createElement(tag);
    node.textContent=text;
    node.className=cls;
    parent.append(node);
    return node;
  }
  const exact = {states:["a","b","test","yes"], start:"a", finals:["yes"],
    rules:[["a","0","0","R","b"],["b","0","0","R","b"],
           ["b","1","1","R","test"],["test","B","B","L","yes"]]};
  const examples = [
    [MODEL.slide225,"0101"],[MODEL.slide225,"0000"],[MODEL.recovery,"0"],
    [{states:["q0","q1","q2"],start:"q0",finals:["q2"],
      rules:[["q0","X","X","L","q1"],["q1","B","1","S","q2"]]}, "X"],
    [exact,"0101"],[exact,"0001"]
  ];
  const notes={
    INIT:"Instala la marca temporal en C2 antes de copiar la palabra.",
    COPY:"Copia la palabra de C1 a C2 hasta llegar al separador p.",
    HOME:"Retrocede en C2 para borrar la marca m y situarse en el origen.",
    LOAD:"Carga en C3 el código binario del estado inicial.",
    RESET_N:"Rebobina C3 antes de comenzar la búsqueda de una regla.",
    RESET_A:"Rebobina C3 para terminar en un estado de aceptación.",
    READY:"La MTU está lista para buscar la regla del estado y símbolo actuales.",
    MATCH:"Compara el origen de la regla en C1 con el estado guardado en C3.",
    READ:"Comprueba si el símbolo requerido coincide con la lectura de C2.",
    SKIP:"Descarta esta regla y avanza hasta el final del registro.",
    REWIND:"Rebobina C3 tras descartar la regla.",
    NEXT:"Busca otro registro o el terminador e.",
    BACK:"La regla coincide. Rebobina C3 para ejecutar la escritura.",
    WRITE:"Escribe en la celda actual de C2 según la regla seleccionada.",
    MOVE:"Desplaza el cabezal de C2 y registra el movimiento en C4.",
    UPDATE:"Actualiza el código de destino en C3, bit a bit.",
    RETURN:"Retrocede en C1 hasta el separador p de la cabecera.",
    HEADER:"Recorre el código inicial y la bandera para volver a la tabla.",
    ACCEPT:"La máquina simulada ha llegado a un estado final.",
    REJECT:"Se agotó la tabla sin hallar una regla. La búsqueda no suma un paso."
  };
  const names=["Programa","Datos","Estado","Traza"];
  const strips=names.map((name,i)=>{
    const tape=add($("tapes"),"div","","tape");
    tape.style.setProperty("--t",["#ffbf76","#84e7cd","#a9c5ff","#e1b5ff"][i]);
    const label=add(tape,"div","","name");
    const b=add(label,"b","");
    add(b,"span","C"+(i+1));
    b.append(name);
    const pos=add(label,"small","");
    const strip=add(tape,"div","","strip");
    strip.setAttribute("role","img");
    return {strip,pos};
  });

  let program, word, encoded, frames, stops, cursor, timer, demo;
  const display=s=>s || "□";
  const source=f=>program.states[parseInt(f.state,2)];
  const nextStop=()=>stops.find(s=>s.micro>cursor)?.micro ?? frames.length-1;
  const previousStop=()=>stops.filter(s=>s.micro<cursor).at(-1)?.micro ?? 0;
  function render() {
    const f=frames[cursor], s=stops.filter(x=>x.micro<=cursor).at(-1);
    const final=cursor===frames.length-1;
    const limited=final && !["ACCEPT","REJECT"].includes(f.phase);
    if(final) pause();
    put("phase",f.phase);
    put("micro",cursor);
    put("step",s?.step ?? 0);
    $("slider").value=cursor;
    $("rule").disabled=$("nextMicro").disabled=$("end").disabled=$("play").disabled=final;
    $("prevMicro").disabled=$("prevRule").disabled=$("begin").disabled=!cursor;
    const half=Math.min(9,Math.max(2,Math.floor((strips[0].strip.clientWidth/31-1)/2)));
    strips.forEach(({strip,pos},i)=>{
      const h=f.heads[i], cells=[];
      strip.replaceChildren();
      pos.textContent="pos. "+h;
      for(let j=h-half;j<=h+half;j++){
        const v=MTU.symbol(f.tapes[i],j);
        const cell=add(strip,"div",display(v),"cell"+(v?"":" blank")+(j===h?" active":""));
        cell.title="C"+(i+1)+" ["+j+"] · "+(v||"blanco");
        cells.push(display(v));
      }
      strip.setAttribute("aria-label",names[i]+", cabeza en "+h+", lee "+(f.read[i]||"blanco")+
        ". Desde "+(h-half)+" hasta "+(h+half)+". "+cells.join(" "));
    });
    const titles={READY:"Frontera",ACCEPT:"Acepta",REJECT:"Rechaza"};
    put("badge",limited?"Límite":titles[f.phase] || (s?"En proceso":"Carga"));
    $("badge").classList.toggle("warn",limited || f.phase==="REJECT");
    put("explain",limited?"Se alcanzó el límite de visualización. El resultado sigue abierto.":notes[f.phase]);
    const n=f.next;
    const writes=n?.write.map((v,i)=>display(v==="~"?f.read[i]:v));
    put("detail",n?"δ"+n.id+"  ·  "+f.phase+" → "+n.to+"   |   C1–C4   lee "+f.read.map(display).join(" ")+
      "   ·   escribe "+writes.join(" ")+"   ·   mueve "+n.move.join(" "):
      "Entrada "+(word||"ε")+"   ·   Movimientos "+(MTU.content(f.tapes[3])||"ε")+"   ·   "+cursor+" micropasos");
    put("source",s?(s!==f?"Último estado ":"Estado ")+source(s):"Preparación");
    put("bits",s?.state??"—");
    const q=s&&source(s), a=s&&(s.read[1]||"B");
    put("context",!s?"La MTU prepara el estado inicial "+program.start+".":s!==f?
      "Última frontera en el micropaso "+s.micro+". C2 leía "+a+".":
      "C2 lee "+a+" en la posición "+s.heads[1]+". "+(program.finals.includes(q)?"Estado final.":""));
    const scan=["MATCH","READ","BACK","SKIP","WRITE","MOVE","UPDATE"].includes(f.phase);
    let index=-1;
    if(scan) index=encoded.records.findIndex(r=>r.offset<=f.heads[0]&&f.heads[0]<r.offset+r.text.length);
    if(f.phase==="READY") index=program.rules.findIndex(r=>r[0]===q&&r[1]===a);
    Array.from($("rules").children).forEach((row,i)=>{
      row.classList.toggle("highlight",i===index);
      if(i===index && (row.offsetTop<$("rules").scrollTop ||
        row.offsetTop+row.offsetHeight>$("rules").scrollTop+$("rules").clientHeight))
        $("rules").scrollTop=row.offsetTop;
    });
    put("meaning",index>=0?(scan?"Registro bajo examen en C1. ":"Regla aplicable en esta frontera. ")+
       encoded.records[index].text : f.phase==="READY"?"No hay una regla aplicable. La MTU recorrerá la tabla.":
       "Cada regla indica estado y lectura → escritura, movimiento y destino.");
    Array.from($("history").rows).forEach((row,i)=>row.classList.toggle("highlight",stops[i]===f));
  }
  function pause(){
    clearInterval(timer);
    timer=null;
    put("play","▶ Reproducir");
  }
  function go(value){pause();cursor=value;render();}
  function play(){
    pause();
    const mode=$("speed").value;
    put("play","Ⅱ Pausar");
    timer=setInterval(()=>{
      cursor=mode==="rule"?nextStop():cursor+1;
      render();
    },mode==="rule"?1000:1000/Number(mode));
  }
  function load(p,w,id){
    pause();
    const value=MTU.encode(p,w);
    const result=MTU.run(value.input);
    program=p;word=w;encoded=value;demo=id;
    ({frames,stops}=result);
    $("demo").selectedIndex=id;
    $("word").value=w;
    $("warning").className="";
    put("warning","Usa 0, 1 o X. Vacío representa ε.");
    $("slider").max=frames.length-1;
    put("input",encoded.input);
    $("rules").replaceChildren();
    p.rules.forEach(([q,a,b,d,t],i)=>{
      const row=add($("rules"),"div","","rule");
      add(row,"span",String(i+1).padStart(2,"0"));
      add(row,"div",q+", "+a+" → "+b+", "+d+", "+t);
      row.title=encoded.records[i].text;
    });
    if(!p.rules.length) put("rules","Sin reglas.");
    $("history").replaceChildren();
    stops.forEach(f=>{
      const row=$("history").insertRow();
      const button=add(row.insertCell(),"button",f.micro,"link");
      button.setAttribute("aria-label","Ir al micropaso "+f.micro);
      row.onclick=()=>go(f.micro);
      [f.step,f.phase,source(f)+" · "+f.state,f.heads[1],MTU.tsvRow(f).split("\t")[4]||"□",f.trace||"ε"]
        .forEach(x=>{row.insertCell().textContent=x;});
    });
    go(stops[0]?.micro??0);
  }
  $("form").onsubmit=e=>{
    e.preventDefault();
    try{load(program,$("word").value,demo);}
    catch(err){put("warning",err.message);$("warning").className="warn";}
  };
  $("word").oninput=()=>{
    pause();
    put("warning",$("word").value===word?"Usa 0, 1 o X. Vacío representa ε.":"Pulsa Cargar para sustituir la entrada "+(word||"ε")+".");
    $("warning").className="";
  };
  $("demo").onchange=()=>{const i=$("demo").selectedIndex;load(...examples[i],i);};
  $("reset").onclick=()=>go(stops[0]?.micro??0);
  $("begin").onclick=()=>go(0);
  $("end").onclick=()=>go(frames.length-1);
  $("rule").onclick=()=>go(nextStop());
  $("prevRule").onclick=()=>go(previousStop());
  $("nextMicro").onclick=()=>go(cursor+1);
  $("prevMicro").onclick=()=>go(cursor-1);
  $("slider").oninput=e=>go(Number(e.target.value));
  $("play").onclick=()=>timer?pause():play();
  $("speed").onchange=()=>{if(timer)play();};
  $("help").onclick=()=>{pause();$("guide").showModal();};
  $("edit").onclick=()=>{
    pause();
    const {states,start,finals,rules}=program;
    const fields=Object.entries({states,start,finals}).map(([k,v])=>'  "'+k+'": '+JSON.stringify(v));
    fields.push('  "rules": [\n    '+rules.map(r=>JSON.stringify(r)).join(",\n    ")+"\n  ]");
    $("json").value="{\n"+fields.join(",\n")+"\n}";
    put("error","");
    $("editor").showModal();
  };
  $("apply").onclick=()=>{
    try{
      const p=JSON.parse($("json").value), w=$("word").value;
      const slot=$("custom").index;
      load(p,w,slot);
      examples[slot]=[p,w];
      $("custom").hidden=false;
      $("editor").close();
    }catch(err){put("error",err instanceof SyntaxError?"JSON inválido. Revisa comas, comillas y corchetes.":err.message);}
  };
  $("export").onclick=()=>{
    const lines=["id\tstep\tphase\tstate\thead\tdata\ttrace\tmicro",
      ...stops.map(f=>"demo"+demo+"_"+(word||"empty")+"\t"+MTU.tsvRow(f))];
    const url=URL.createObjectURL(new Blob([lines.join("\n")+"\n"],{type:"text/tab-separated-values"}));
    const a=document.createElement("a");
    a.download="mtu-"+(word||"vacia")+".tsv";a.href=url;a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  put("hash",MODEL.sha256.slice(0,12));
  load(...examples[0],0);
  window.addEventListener("resize",render);
})();
