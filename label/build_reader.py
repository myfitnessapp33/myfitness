"""Makes ocr/reader/ (det.onnx, rec.onnx, worker.js) for the web app's label reader.
pip install rapidocr onnxruntime onnx --break-system-packages;  npm pack onnxruntime-web@1.31.1
(from its dist/: ort.wasm.min.js, ort-wasm-simd-threaded.wasm, ort-wasm-simd-threaded.mjs)
python3 build_reader.py OUT_FOLDER     A changed model needs a new file name or a new cache name in sw.js (mf-ocr-1)."""
import onnx,numpy as np,json,os,sys,rapidocr
from onnx import numpy_helper as H,helper,TensorProto as T
R=os.path.join(os.path.dirname(rapidocr.__file__),'models','');OUT=sys.argv[1];HERE=os.path.dirname(os.path.abspath(__file__))
def half(m):   # weights stored in half precision, turned back to 32 bit when loaded
    g=m.graph;new=[];casts=[]
    for t in g.initializer:
        x=H.to_array(t)
        if x.dtype==np.float32 and x.size>=64:
            h=x.astype(np.float16);assert np.isfinite(h).all();new.append(H.from_array(h,t.name+'_h'));casts.append(helper.make_node('Cast',[t.name+'_h'],[t.name],to=T.FLOAT))
        else:new.append(t)
    for nd in g.node:
        if nd.op_type=='Constant':
            for a in nd.attribute:
                if a.name=='value' and a.t.data_type==T.FLOAT and H.to_array(a.t).size>=64:
                    o=nd.output[0];new.append(H.from_array(H.to_array(a.t).astype(np.float16),o+'_h'));casts.append(helper.make_node('Cast',[o+'_h'],[o],to=T.FLOAT));nd.op_type='__drop'
    nodes=casts+[x for x in g.node if x.op_type!='__drop'];del g.node[:];g.node.extend(nodes);del g.initializer[:];g.initializer.extend(new);del m.metadata_props[:];del g.value_info[:]
    return m
onnx.save(half(onnx.load(R+'PP-OCRv6_det_small.onnx')),OUT+'/det.onnx')
m=onnx.load(R+'PP-OCRv6_rec_small.onnx');D={p.key:p.value for p in m.metadata_props}['character'].split('\n');m=half(m);g=m.graph;N=len(D)+2
keep=[0];cs=['']   # 0 = nothing, last = space; only Latin letters, digits and signs stay
for i,c in enumerate(D):
    if len(c)==1 and (33<=ord(c)<=126 or 0xC0<=ord(c)<=0x17F or c in '°½¼±≤≥€‰·•–—’'):keep.append(i+1);cs.append(c)
keep.append(len(D)+1);cs.append(' ')
for k,t in enumerate(g.initializer):
    if N in t.dims:g.initializer[k].CopyFrom(H.from_array(H.to_array(t)[...,keep].copy(),t.name))
g.output[0].type.tensor_type.shape.dim[2].dim_value=len(keep);onnx.checker.check_model(m);onnx.save(m,OUT+'/rec.onnx')
open(OUT+'/worker.js','w').write(open(HERE+'/worker.src.js').read().replace('__CHARS__',json.dumps(cs,ensure_ascii=False)));print(len(cs),'letters')
