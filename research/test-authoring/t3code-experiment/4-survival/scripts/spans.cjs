// spans.cjs FILE: print [{title|null, start, end}] for every it/test call (1-based lines); placeholders in a title become \0.
const ts=require("/home/t3/tmp/test-survival/ts/lib/typescript.js"),fs=require("fs"),f=process.argv[2];
const s=ts.createSourceFile(f,fs.readFileSync(f,"utf8"),ts.ScriptTarget.Latest,true,f.endsWith("x")?ts.ScriptKind.TSX:ts.ScriptKind.TS),out=[];
const root=e=>{while(true){if(ts.isPropertyAccessExpression(e)||ts.isCallExpression(e)||ts.isTaggedTemplateExpression(e))e=e.expression??e.tag;else return ts.isIdentifier(e)?e.text:""}};
const text=n=>ts.isStringLiteralLike(n)?n.text:ts.isTemplateExpression(n)?n.head.text+n.templateSpans.map(x=>"\0"+x.literal.text).join(""):null;
const fn=n=>n&&(ts.isArrowFunction(n)||ts.isFunctionExpression(n)||ts.isCallExpression(n)||ts.isIdentifier(n));
(function v(n){if(ts.isCallExpression(n)&&/^(it|test|effectIt|layerIt)$/i.test(root(n.expression))&&n.arguments.length>=2&&fn(n.arguments[1])&&!/\.(each|for|layer|extend)$/.test(n.expression.getText(s).slice(-12))){
 const L=p=>s.getLineAndCharacterOfPosition(p).line+1;out.push({title:text(n.arguments[0]),start:L(n.getStart(s)),end:L(n.getEnd())})}
 ts.forEachChild(n,v)})(s);console.log(JSON.stringify(out));
