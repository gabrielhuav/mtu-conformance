/* Prueba opcional en Chromium sin conexión. */
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const {pathToFileURL} = require("node:url");
const path = require("node:path");
(async()=>{
  const browser=await chromium.launch({headless:true,channel:process.env.MTU_BROWSER});
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1360,height:900}});
    const errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    await page.goto(pathToFileURL(path.resolve(__dirname,process.env.MTU_FILE || "index.html")).href);
    const check=async(id,s)=>assert.equal(await page.textContent("#"+id),s);
    const pick=async i=>page.selectOption("#demo",{index:i});
    const click=async id=>page.click("#"+id);
    if(process.env.MTU_PREVIEW) await page.screenshot({path:path.join(__dirname,"preview.png")});
    await check("phase","READY"); await check("micro","17");
    assert.equal(await page.locator(".active").count(),4);
    await click("rule"); await check("micro","49");
    await click("rule"); await check("phase","ACCEPT"); await check("micro","90");
    await click("prevRule"); await check("micro","49");
    await click("begin"); await check("phase","INIT");
    await click("nextMicro"); await check("phase","COPY");
    await click("reset"); await check("micro","17");
    await click("play"); await page.waitForFunction(()=>Number(document.querySelector("#micro").textContent)>17);
    await click("play"); await check("play","▶ Reproducir");
    await pick(1);await click("end");await check("phase","REJECT");await check("micro","250");
    const [download]=await Promise.all([page.waitForEvent("download"),click("export")]);
    const tsv=require("node:fs").readFileSync(await download.path(),"utf8").trimEnd().split("\n");
    assert.equal(tsv.length,7);
    assert.equal(tsv.at(-1),"demo1_0000\t4\tREJECT\t01\t4\t0:0,1:0,2:0,3:0\tRRRR\t250");
    await pick(4);await click("end");await check("phase","REJECT");await check("micro","173");await check("step","2");
    await pick(5);await click("end");await check("phase","ACCEPT");await check("micro","283");await check("step","5");
    await pick(2);await click("end");await check("phase","ACCEPT");await check("step","2");
    await pick(3);await click("rule");await check("source","Estado q1");
    assert.equal(await page.locator(".name small").nth(1).textContent(),"pos. -1");
    await page.fill("#word","B");await page.press("#word","Enter");assert.ok(await page.locator(".warn").count());
    await page.fill("#word","");await page.press("#word","Enter");await check("phase","READY");
    await click("edit");
    assert.equal(JSON.parse(await page.inputValue("#json")).rules.length,2);
    await page.fill("#json","{}");await click("apply");assert.ok(await page.textContent("#error"));
    await page.fill("#json",JSON.stringify({states:["fin"],start:"fin",finals:["fin"],rules:[]}));
    await click("apply");await check("phase","ACCEPT");await check("step","0");
    await pick(0);
    for(const width of [320,390,720,860,1024,1280]){
      await page.setViewportSize({width,height:850});
      await page.waitForTimeout(60);
      assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth),"Ancho "+width);
      if(process.env.MTU_PREVIEW&&width===390) await page.screenshot({path:path.join(__dirname,"mobile.png")});
    }
    assert.deepEqual(errors,[]);
    console.log("Interfaz verificada sin conexión en Chromium.");
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
