"""Optional Node 18+ DOM simulation against the real local HTTP handler."""
import buglens as b
import threading, subprocess, json, re
with b.ThreadingHTTPServer(('127.0.0.1',0),b.Desk) as server:
 worker=threading.Thread(target=server.serve_forever)
 js=b.PAGE.split('<script>')[1].split('</script>')[0]
 stub="""
const assert=require('assert'),window={innerWidth:1200};
let captured,download;
URL.createObjectURL=blob=>{captured=blob;return 'blob:local'};
class E{
 click(){download=this.download}
 constructor(){this.children=[];this.dataset={};this.classList={toggle(){}}}
 append(...a){this.children.push(...a)}
 replaceChildren(...a){this.children=a}
 focus(){}
 setAttribute(){}
 querySelector(){return new E()}
}
const ids=Object.fromEntries(IDS.map(k=>[k,new E()]));
const document={getElementById:k=>ids[k],createElement:()=>new E(),querySelectorAll:()=>[]};
ids.sample.value='export'; ids.mode.value='demo';
const base='http://127.0.0.1:PORT';
const fetch=(path,opt)=>global.fetch(base+path,{...opt,headers:{...opt.headers,Origin:base}});
""".replace('IDS',json.dumps(re.findall(r'id="([^"]+)"',b.PAGE))).replace('PORT',str(server.server_port))
 checks=r"""
async function wait(){while(busy)await new Promise(resolve=>setTimeout(resolve,20));assert(last,ids.status.textContent)}
(async()=>{
await wait(); assert.equal(last.label,'Possible duplicate');
ids.exupload.onclick();await wait();assert.equal(last.label,'Possible duplicate');assert.equal(ids.guidance.children.length,3);
assert.equal(ids.guidance.children[0].children.length,4);
assert(ids.reply.value.includes('Ubuntu'));ids.evidence.onclick();assert.equal(ids.evidencePane.hidden,false);
ids.draft.onclick();assert.equal(ids.responsePane.hidden,false);
assert(ids.reading.textContent.includes('\n\nSteps to reproduce\n1. Select a 100 MB document.\n2. Click Upload.\n\nExpected:'));assert(!ids.reading.textContent.includes('\\n'));assert.equal(last.review.plan.length,7);assert(last.review.plan.some(x=>x.step.includes('Ubuntu')));
const cb=ids.steps.children[0].children[0];cb.checked=true;cb.onchange();assert.equal(ids.progress.textContent,'1 / 7');
ids.choice.value='accept';ids.choice.onchange();assert.equal(last.review.finalLabel,last.label);
ids.choice.value='reject';ids.choice.onchange();assert.equal(last.review.finalLabel,null);
ids.choice.value='override';ids.choice.onchange();ids.save.onclick();assert(ids.resolution.textContent.includes('different'));
ids.replacement.value='Possible bug';ids.replacement.onchange();
ids.note.value='Need another test';ids.note.oninput();ids.reply.value='Edited';ids.reply.oninput();
ids.save.onclick();assert.equal(download,'buglens-review.json');
const out=JSON.parse(await captured.text());
assert.equal(out.originalDraft,last.reply);assert(out.exportedAt);assert.equal(out.review.note,'Need another test');assert.equal(out.review.finalLabel,'Possible bug');
assert.equal(out.label,'Possible duplicate');assert.equal(out.reply,'Edited');assert.notEqual(out.originalDraft,'Edited');
assert(out.review.plan[0].checked);assert.equal(out.verified,false);
assert(last.review.plan[0].step.includes('Select a 100 MB document'));
assert.equal(visibleReport('<!-- template -->\nReport'),'Report');
ids.replacement.value='Feature request';ids.replacement.onchange();assert.equal(last.review.plan.length,2);
assert.equal(ids.planTitle.textContent,'Validation plan');
ids.replacement.value='Possible bug';ids.replacement.onchange();
assert.equal(last.review.plan.length,7);
ids.steps.children[0].children[0].checked=true;ids.steps.children[0].children[0].onchange();
replay();assert.equal(last.review.action,'pending');assert(last.review.plan.some(x=>x.step.includes('client and host')));assert.equal(last.label,'Possible regression');assert.equal(ids.guidance.children.length,0);
ids.exsync.onclick();await wait();assert.equal(last.label,'Needs details');assert.equal(last.review.action,'pending');ids.past.children[1].onclick();assert.equal(ids.reply.value,'Edited');assert.equal(ids.note.value,'Need another test');assert.equal(ids.choice.value,'override');assert.equal(ids.progress.textContent,'1 / 7');draw({...last,manualLeads:[{title:'Second result',url:'https://github.com/a/b/issues/1',shared:['remote','editor']}]});assert(ids.refs.children.length>0);console.log('Desk flow OK')
})()
"""
 worker.start()
 try:
  subprocess.run(['node','-'],input=stub+js+checks,encoding='utf8',check=True,timeout=20)
 finally:
  server.shutdown()
  worker.join()
