// Optional staging layout helper; not final rendering or submission.
// Node >=20.19; run against exact reviewed guide/script in a fresh output directory.
// No network/DB/credentials. Do not put staging outputs in Software or the three-item delivery.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
function prepare(source,kind){
 const guide=kind==="guide";if(!guide&&kind!=="script")throw Error("kind");
 const lines=source.replace(/\r\n/g,"\n").split("\n"),marker=guide?"## Appendix D — editorial verification and remaining gates (internal; omit from professor PDF)":"## Editor-only continuity";
 const end=lines.indexOf(marker);if(end<0||lines.lastIndexOf(marker)!==end)throw Error("editorial boundary");
 const edits=[];let body=lines.slice(0,end).join("\n");
 const pairs=guide?[
 ["Eclipse 2025-09 export/reimport was reported in Report217; latest exact export and debugger have not been independently inspected in this chat.","An earlier Eclipse 2025-09 export/reimport was reported; final exact export and debugger verification remain pending."],
 ["field/query source references in Report221","field/query source references in Appendix B"],
 ["Report218/219/221 describe directed residuals; no production readiness claim.","CSV replay, settlement retry, ended-project parity and V11 recovery checks remain unresolved; no production readiness claim."],
 ["prior Report218 and 220 source maps for remaining boundaries","Appendices A and C for remaining operation boundaries"],
 ["V8–V11 prior Report219 full exact reads.","V8–V11 definitions are listed below."]
 ]:[
 ["Old Report200 40-shot two-edition manuscript (9034275ecbd70b90b7f088fc00264746511a40a2, 420 lines) was reopened; its course evidence objectives are retained below, its A-specific commands, methods, deletion and dual-edition claims superseded by Report214.","The recording follows the single final software and retains the course evidence objectives."],
 ["Guide224/221 ER model","Project Guide core relationship model and Appendix B"],
 ["Guide224 and Report221","Project Guide Appendix B"],
 ["Guide224","Project Guide"],
 ["Report221","the documented legacy requirement parity finding"],
 ["full Report220","the Postman collection references"],
 ["Report220","the Project Guide route reference"]
 ];
 for(const [x,y] of pairs){if(!body.includes(x))throw Error("Missing editorial anchor "+x);body=body.replaceAll(x,y);edits.push({from:x,to:y})}
 if(/\b(?:Report\d+|Guide22\d|Script22\d)\b/.test(body))throw Error("Unreconciled internal locator");
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
 const inline=s=>{let out="",last=0;for(const m of String(s).matchAll(/`([^`]+)`|\*\*([^*]+)\*\*|\[([^\]\n]+)\]\((https?:\/\/[^)\s]+)\)/g)){out+=esc(s.slice(last,m.index));out+=m[1]!=null?"<code>"+esc(m[1])+"</code>":m[2]!=null?"<strong>"+esc(m[2])+"</strong>":'<a href="'+esc(m[4])+'">'+esc(m[3])+"</a>";last=m.index+m[0].length}return out+esc(s.slice(last))};
 const row=s=>s.startsWith("|")&&s.endsWith("|"),cells=s=>s.slice(1,-1).split(/(?<!\\)\|/).map(x=>x.trim().replace(/\\\|/g,"|"));
 const input=body.split("\n"),chunks=[],md=[],toc=[],tables=[];let i=0,n=0,total=0,cc=0,emitted=0,stacked=0,code=0;
 while(i<input.length){const line=input[i];if(!line.trim()){md.push(line);i++;continue}
 if(line.startsWith("```")){let j=i+1;while(j<input.length&&!input[j].startsWith("```"))j++;if(j===input.length)throw Error("unclosed code");chunks.push("<pre><code>"+esc(input.slice(i+1,j).join("\n"))+"</code></pre>");md.push(...input.slice(i,j+1));code++;i=j+1;continue}
 const hd=line.match(/^(#{1,4}) (.+)$/);if(hd){const k=hd[1].length,id="sec-"+(++n);if(k===2)toc.push([id,hd[2]]);chunks.push(`<h${k} id="${id}"${!guide&&/^S\d+ /.test(hd[2])?' class="scene"':""}>${inline(hd[2])}</h${k}>`);md.push(line);i++;continue}
 if(row(line)){const header=cells(line);if(!row(input[i+1]??"")||cells(input[i+1]).length!==header.length||!cells(input[i+1]).every(v=>/^:?-+:?$/.test(v)))throw Error("bad table header "+i);let j=i+2,rr=[];while(j<input.length&&row(input[j])){const c=cells(input[j]);if(c.length!==header.length)throw Error("bad table row "+j);rr.push(c);j++}
 const wide=header.length>=5||rr.some(c=>c.some(v=>v.length>300));tables.push({rows:rr.length,columns:header.length,layout:wide?"stacked":"table"});total+=rr.length;cc+=rr.length*header.length;
 if(wide){stacked+=rr.length;for(const c of rr){chunks.push('<section class="record"><dl>'+c.map((v,k)=>{emitted++;return "<dt>"+inline(header[k])+"</dt><dd>"+inline(v)+"</dd>"}).join("")+"</dl></section>");md.push(...c.map((v,k)=>"- **"+header[k]+":** "+v),"")}}
 else{chunks.push("<table><thead><tr>"+header.map(v=>"<th>"+inline(v)+"</th>").join("")+"</tr></thead><tbody>"+rr.map(c=>"<tr>"+c.map(v=>{emitted++;return "<td>"+inline(v)+"</td>"}).join("")+"</tr>").join("")+"</tbody></table>");md.push(...input.slice(i,j))}i=j;continue}
 if(line.startsWith("- ")){let j=i,items=[];while(j<input.length&&input[j].startsWith("- ")){items.push("<li>"+inline(input[j].slice(2))+"</li>");j++}chunks.push("<ul>"+items.join("")+"</ul>");md.push(...input.slice(i,j));i=j;continue}
 chunks.push("<p>"+inline(line)+"</p>");md.push(line);i++}
 if(cc!==emitted||total!==(guide?328:121))throw Error("table inventory drift "+JSON.stringify({cc,emitted,total}));
 const title=guide?"OrgResource Project Guide":"OrgResource Demonstration Script";
 const css=`@page{size:A4;margin:18mm 17mm}*{box-sizing:border-box}body{max-width:850px;margin:auto;padding:24px;font:10.5pt/1.45 Arial,sans-serif;color:#172535}h1{font-size:27pt;color:#173b58}h2{font-size:17pt;color:#173b58;border-bottom:1px solid #bdc9d1;padding-bottom:5px;margin-top:24px}h3{font-size:13pt;color:#234e68}h1,h2,h3,h4,dt{break-after:avoid;page-break-after:avoid}p,li,dd,td,th{overflow-wrap:anywhere;orphans:3;widows:3}p{margin:7px 0}ul{padding-left:20px}code{font:9.2pt Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;border:1px solid #d1dce5;padding:10px;background:#f4f6f8}table{width:100%;border-collapse:collapse;margin:10px 0;font-size:9.5pt}th,td{vertical-align:top;border:1px solid #c8d2da;padding:6px}th{text-align:left;background:#e8eff4;color:#173b58}thead{display:table-header-group}tr,.record{break-inside:avoid;page-break-inside:avoid}.record{border:1px solid #c8d2da;border-left:3px solid #476e88;padding:8px 10px;margin:9px 0}dl{margin:0}dt{font-weight:bold;font-size:9pt;color:#31516a}dd{margin:0 0 5px;white-space:pre-wrap}nav{padding:10px 14px;border:1px solid #c8d2da}nav ol{columns:2;padding-left:20px}nav li{margin:3px 0;font-size:9.5pt}.scene{break-before:page;page-break-before:always}@media print{body{max-width:none;padding:0}a{color:inherit;text-decoration:none}nav{break-after:page;page-break-after:always}*{print-color-adjust:exact}}`;
 const html='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>'+title+'</title><style>'+css+'</style></head><body><nav aria-label="Contents"><strong>Contents</strong><ol>'+toc.map(([id,v])=>'<li><a href="#'+id+'">'+inline(v)+'</a></li>').join("")+'</ol></nav><main>'+chunks.join("\n")+'</main></body></html>';
 return {html,markdown:md.join("\n").trimEnd()+"\n",manifest:{kind,excludedEditorialLines:lines.length-end,edits,tables,rows:total,cells:cc,emittedCells:emitted,stackedRows:stacked,headings:n,codeBlocks:code}};
}
const args=process.argv.slice(2);
if(args.length!==3)throw Error("Usage: node 225_PREPARE_ACADEMIC_RENDER.mjs GUIDE.md SCRIPT.md NEW_OUTPUT_DIR");
const [g,s,out]=args.map(x=>path.resolve(x));
if(fs.existsSync(out))throw Error("Existing output directory refused.");
const inputs=[["guide",g],["script",s]].map(([kind,p])=>{const source=fs.readFileSync(p,"utf8");return {kind,p,source,result:prepare(source,kind)}});
fs.mkdirSync(out);
const hash=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
for(const f of inputs){fs.writeFileSync(path.join(out,f.kind+".html"),f.result.html,{flag:"wx"});fs.writeFileSync(path.join(out,f.kind+".md"),f.result.markdown,{flag:"wx"})}
fs.writeFileSync(path.join(out,"preflight.json"),JSON.stringify(inputs.map(f=>({source:path.basename(f.p),sourceSha256:hash(f.source),htmlSha256:hash(f.result.html),markdownSha256:hash(f.result.markdown),...f.result.manifest})),null,2)+"\n",{flag:"wx"});
console.log("Staging sources prepared; actual PDF/DOCX conversion and page inspection remain required.");
