global.window=global;global.window.__mfNative=null;require("/home/claude/myfitness/label-ocr.js");
const o=JSON.parse(require("fs").readFileSync(process.env.M||"merged.json"));for(const n of process.argv.slice(2))o[n].raws.forEach((r,i)=>{console.log("#####",n,i);console.log(mfLabelRows(r))})
