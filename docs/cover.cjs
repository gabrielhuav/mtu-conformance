// Render a real simulator frame as an accessible SVG for GitHub Markdown.
const fs = require("node:fs"), path=require("node:path"), vm=require("node:vm");
const root=path.join(__dirname,"..","simulator");
const {MODEL,MTU}=vm.runInNewContext(["model.js","engine.js"].map(
  file=>fs.readFileSync(path.join(root,file),"utf8")).join("\n")+";({MODEL,MTU})");
const f=MTU.run(MTU.encode(MODEL.slide225,"0101").input).stops.at(-1);
if(f.phase!=="ACCEPT"||f.step!==2||f.micro!==90)throw Error("Unexpected course run");
for(const es of [true,false]){
  const palette=["#84bcff","#50ecac","#dcbbff","#ffcc77"];
  const name=es?["Programa","Datos","Estado","Historial"]:["Program","Data","State","History"];
  const title=es?"Máquina de Turing universal":"Universal Turing machine";
  const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="358" viewBox="0 0 1200 358" role="img" aria-labelledby="title desc">',
    '<title id="title">'+title+'</title><desc id="desc">'+(es?"Ventana de nueve celdas por cinta al aceptar 0101. Las columnas de color marcan cada cabezal.":"Nine cells around each head on accepting 0101. Colored cells are under the heads.")+'</desc>',
    '<defs><linearGradient id="bg" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#0b111a"/><stop offset="1" stop-color="#122536"/></linearGradient></defs>',
    '<rect width="1200" height="358" rx="20" fill="url(#bg)"/>',
    '<g font-family="Inter, Segoe UI, Arial, sans-serif" fill="#fafcff">'];
  function txt(x,y,label,size,fill,style=""){
    svg.push('<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+fill+'" '+style+'>'+label+'</text>');
  }
  const bold='font-weight="700"',mono='font-family="Consolas, monospace"';
  txt(49,59,es?"TEORÍA DE LA COMPUTACIÓN":"THEORY OF COMPUTATION",18,palette[1],bold+' letter-spacing="2.6"');
  txt(45,132,es?"Máquina de Turing":"Universal Turing",51,"#ffffff",bold);
  txt(45,190,es?"universal":"machine",51,"#ffffff",bold);
  txt(49,244,es?"Cuatro cintas · JFLAP 7.1":"Four tapes · JFLAP 7.1",26,"#cbdaef");
  svg.push('<path d="M49 273H495" stroke="#3e596a"/>');
  txt(49,313,"GABRIEL HURTADO AVILÉS",18,"#e4ecf9",bold+' letter-spacing="2"');
  txt(594,56,"III-225   /   0101",20,"#e5eefa",mono+' font-weight="700"');
  txt(1147,56,es?"ACEPTA   ·   PASO 90":"ACCEPT   ·   STEP 90",18,palette[1],bold+' text-anchor="end"');
  for(let i=0;i<4;i++){
    const y=85+55*i;
    txt(594,y+29,name[i],21,palette[i],bold);
    for(let j=-4;j<=4;j++){
      const x=742+(j+4)*45, value=f.tapes[i].get(f.heads[i]+j);
      svg.push('<rect x="'+x+'" y="'+y+'" width="40" height="41" rx="6" stroke="'+(j===0?palette[i]:"#3e5265")+'" fill="'+(j===0?palette[i]:"#192c3c")+'"/>');
      if(value)txt(x+20,y+29,value,23,j===0?"#09101c":"#f5faff",mono+' text-anchor="middle" font-weight="700"');
      else svg.push('<rect x="'+(x+15)+'" y="'+(y+15)+'" width="10" height="10" fill="none" stroke="'+(j===0?"#09101c":"#92a7bb")+'" stroke-width="1.5"/>');
    }
  }
  txt(594,329,es?"En color, la celda bajo cada cabezal.":"Color marks the cell under each head.",18,"#c0d1e4");
  svg.push("</g></svg>");
  const data=svg.join("\n")+"\n",dest=path.join(__dirname,es?"mtu.svg":"mtu-en.svg");
  if(process.argv.includes("--check")){
    if(fs.readFileSync(dest,"utf8").replaceAll("\r","")!==data)throw Error(dest);
  }else fs.writeFileSync(dest,data);
}
