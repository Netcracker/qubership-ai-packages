// graft.cjs BASE WRITER LATER: print LATER with the statements the writer added or changed since BASE, plus the declarations and imports they need.
const ts=require("/home/t3/tmp/test-survival/ts/lib/typescript.js"),fs=require("fs");
const parse=f=>{const t=fs.readFileSync(f,"utf8");return ts.createSourceFile(f+(f.endsWith("x")?"":".ts"),t,ts.ScriptTarget.Latest,true,/x$/.test(process.argv[5]||"")?ts.ScriptKind.TSX:ts.ScriptKind.TS)};
const [B,W,L]=process.argv.slice(2,5).map(parse);
const lit=n=>ts.isStringLiteralLike(n)?n.text:ts.isTemplateExpression(n)?n.getText():null;
const fn=n=>n&&(ts.isArrowFunction(n)||ts.isFunctionExpression(n))&&ts.isBlock(n.body)?n:null;
function call(s){return ts.isExpressionStatement(s)&&ts.isCallExpression(s.expression)?s.expression:null}
function body(s){const c=call(s);if(!c)return null;const t=c.arguments.length&&lit(c.arguments[0]);const f=fn(c.arguments[c.arguments.length-1]);
 if(!f)return null;const head=c.expression.getText();if(/^describe/.test(head)||/\blayer\(/.test(head))return f.body;return null}
function key(s){if(ts.isImportDeclaration(s))return"import";const c=call(s);if(c){const t=c.arguments.length?lit(c.arguments[0]):null;
  const root=c.expression.getText().match(/^[\w$]+/);
  if(t!==null){return(body(s)?"d:":"t:")+t+(t.startsWith("$")||t.startsWith("%")?"|"+c.expression.getText().replace(/\s+/g," "):"")}
  return body(s)?"d:"+c.expression.getText().replace(/\s+/g," ").slice(0,200):"x:"+s.getText()}
 const d=decl(s);return d.length?"n:"+d.join(","):"x:"+s.getText()}
function names(n){return ts.isIdentifier(n)?[n.text]:ts.isObjectBindingPattern(n)||ts.isArrayBindingPattern(n)?n.elements.flatMap(e=>e.name?names(e.name):[]):[]}
function decl(s){if(ts.isVariableStatement(s))return s.declarationList.declarations.flatMap(d=>names(d.name));
 if((ts.isFunctionDeclaration(s)||ts.isClassDeclaration(s)||ts.isInterfaceDeclaration(s)||ts.isTypeAliasDeclaration(s)||ts.isEnumDeclaration(s))&&s.name)return[s.name.text];return[]}
function bound(i){const c=i.importClause;if(!c)return[];const o=[];if(c.name)o.push([c.name.text,"default"]);const b=c.namedBindings;
 if(b)ts.isNamespaceImport(b)?o.push([b.name.text,"*"]):b.elements.forEach(e=>o.push([e.name.text,"n",e.getText(),c.isTypeOnly]));return o}
function keyed(list){const seen={},m=new Map();for(const s of list){let k=key(s);if(k==="import")continue;const n=seen[k]=(seen[k]||0)+1;m.set(k+"#"+n,s)}return m}
const os=require("os"),path=require("path"),cp=require("child_process");
function three(w,b,l){if(l===b)return w;const d=fs.mkdtempSync(path.join(os.tmpdir(),"graft-"));["w","b","l"].forEach((n,i)=>fs.writeFileSync(path.join(d,n),[w,b,l][i]+"\n"));
 const r=cp.spawnSync("git",["merge-file","-p","w","b","l"],{cwd:d,encoding:"utf8"});fs.rmSync(d,{recursive:true});return r.status===0?r.stdout.replace(/\n$/,""):w}
const edits=[],added=[];// edits against L: {pos,end,text}
const full=s=>s.getFullText().replace(/^\s*\n/,"");
function merge(bs,ws,ls,lend){const b=keyed(bs),w=keyed(ws),l=keyed(ls);let anchor=null;
 for(const[k,s]of w){const o=b.get(k),t=l.get(k);
  if(o&&o.getText()===s.getText()){if(t)anchor=t;continue}
  if(o&&t&&body(s)&&body(o)&&body(t)){merge(body(o).statements,body(s).statements,body(t).statements,body(t).getEnd()-1);anchor=t;continue}
  added.push(s);
  if(t){edits.push({pos:t.getStart(),end:t.getEnd(),text:o?three(s.getText(),o.getText(),t.getText()):s.getText()});anchor=t}
  else{const p=anchor?anchor.getEnd():lend;edits.push({pos:p,end:p,text:"\n"+full(s)+"\n"})}}}
merge(B.statements,W.statements,L.statements,L.getEnd());
// declarations and imports that the grafted code uses and LATER lacks
const lnames=new Set();(function v(n){if(ts.isSourceFile(n)||ts.isBlock(n))n.statements.forEach(s=>decl(s).forEach(x=>lnames.add(x)));ts.forEachChild(n,v)})(L);
const limp=new Map();L.statements.filter(ts.isImportDeclaration).forEach(i=>bound(i).forEach(x=>limp.set(x[0],i)));
const wdecl=new Map();W.statements.forEach(s=>decl(s).forEach(x=>wdecl.set(x,s)));
const wimp=new Map();W.statements.filter(ts.isImportDeclaration).forEach(i=>bound(i).forEach(x=>wimp.set(x[0],[i,x])));
const used=new Set(),queue=[...added],have=new Set(added);added.forEach(s=>decl(s).forEach(x=>lnames.add(x)));
const pre=[],imps=[];
while(queue.length){(function v(n){if(ts.isIdentifier(n)&&!(ts.isPropertyAccessExpression(n.parent)&&n.parent.name===n))used.add(n.text);ts.forEachChild(n,v)})(queue.pop());
 for(const x of used){if(lnames.has(x)||limp.has(x))continue;
  if(wimp.has(x)){const[i,q]=wimp.get(x),m=i.moduleSpecifier.getText();limp.set(x,i);
   imps.push(q[1]==="n"?`import ${q[3]?"type ":""}{ ${q[2]} } from ${m};`:q[1]==="*"?`import * as ${x} from ${m};`:`import ${x} from ${m};`)}
  else if(wdecl.has(x)&&!have.has(wdecl.get(x))){const s=wdecl.get(x);have.add(s);decl(s).forEach(y=>lnames.add(y));pre.push(s);queue.push(s)}}}
const li=L.statements.filter(ts.isImportDeclaration).pop(),ip=li?li.getEnd():0;
pre.sort((a,b)=>a.pos-b.pos);
edits.push({pos:ip,end:ip,text:"\n"+imps.join("\n")+"\n"+pre.map(full).join("\n")+"\n",first:1});
let t=L.text;edits.map((e,i)=>({...e,i})).sort((a,b)=>b.pos-a.pos||b.end-a.end||(b.first?-1:0)-(a.first?-1:0)||b.i-a.i).forEach(e=>{t=t.slice(0,e.pos)+e.text+t.slice(e.end)});
process.stdout.write(t);
