global.window=global;global.window.__mfNative=null;require("/home/claude/myfitness/label-ocr.js");
const fs=require("fs"),o=JSON.parse(fs.readFileSync(process.argv[2])),r={};for(const n in o)r[n]=o[n].raws?mfLabelFromRaws(o[n].raws):mfLabelParse(mfLabelRows(o[n].raw));fs.writeFileSync(process.argv[3],JSON.stringify(r));
