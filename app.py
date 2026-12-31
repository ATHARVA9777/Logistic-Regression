import math
import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request

BASE = Path(__file__).parent
app = Flask(__name__)

with open(BASE / "LogisticRegression.pkl", "rb") as f:
    model = pickle.load(f)
FEATURES = list(model.feature_names_in_)


PAGE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Diabetes risk check</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;font-family:'Bricolage Grotesque',system-ui,sans-serif;color:#f4f1ff;min-height:100vh;
background:radial-gradient(circle at 15% 10%,#46207a,transparent 45%),radial-gradient(circle at 90% 90%,#0b6a75,transparent 45%),#160f2e}
main{max-width:1150px;margin:auto;padding:24px;display:grid;grid-template-columns:1fr 1.2fr;gap:32px}
h1{font-size:2.6rem;line-height:1.05;margin:0 0 8px}
.stage{position:sticky;top:16px;align-self:start;text-align:center}
#orb{height:380px;cursor:grab;touch-action:none}
.score{font-size:4rem;font-weight:700;transition:color .4s}
fieldset{border:1px solid #ffffff26;background:#ffffff0d;border-radius:18px;margin:0 0 18px;padding:16px;
display:grid;grid-template-columns:1fr 1fr;gap:16px}
legend{font-weight:700;font-size:1.15rem;padding:0 6px}
label{display:block;font-size:.9rem}
input[type=number]{width:100%;margin-top:4px;padding:8px;border-radius:8px;border:1px solid #ffffff33;background:#0e0920;color:inherit;font:inherit}
input[type=range]{width:100%;accent-color:#48e5c2}
select{width:100%;margin-top:4px;padding:9px;border-radius:8px;background:#0e0920;color:inherit;font:inherit}
small{opacity:.7}
@media(max-width:800px){main{grid-template-columns:1fr;padding:14px}.stage{position:static}#orb{height:280px}fieldset{grid-template-columns:1fr}}
</style>
</head>
<body>
<div id="root"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/react/18.3.1/umd/react.production.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/react-dom/18.3.1/umd/react-dom.production.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/htm@3.1.1/dist/htm.umd.js"></script>
<script>
const {useState,useEffect,useRef}=React, html=htm.bind(React.createElement);
// key, label, min, max, step, default
const GROUPS={
"About you":[["age","Age (years)",18,90,1,45],["bmi","BMI",15,50,.1,25.5],
 ["waist_to_hip_ratio","Waist-to-hip ratio",.6,1.2,.01,.86],
 ["physical_activity_minutes_per_week","Activity (minutes per week)",0,600,5,120],
 ["family_history_diabetes","Family history of diabetes"]],
"Heart and lipids":[["systolic_bp","Systolic BP (mmHg)",80,200,1,120],["diastolic_bp","Diastolic BP (mmHg)",50,130,1,78],
 ["cholesterol_total","Total cholesterol (mg/dL)",100,350,1,190],["hdl_cholesterol","HDL (mg/dL)",20,100,1,52],
 ["ldl_cholesterol","LDL (mg/dL)",40,250,1,110],["triglycerides","Triglycerides (mg/dL)",40,500,1,135]],
"Blood sugar":[["glucose_fasting","Fasting glucose (mg/dL)",60,250,1,98],
 ["glucose_postprandial","After-meal glucose (mg/dL)",70,350,1,140],
 ["insulin_level","Insulin (µU/mL)",2,40,.1,9],["hba1c","HbA1c (%)",4,12,.1,5.8]]};
const start={};Object.values(GROUPS).flat().forEach(f=>start[f[0]]=f[5]??0);
const colorFor=p=>p==null?"#8f86b8":`hsl(${165-165*p},85%,62%)`;

function Orb({risk}){
 const el=useRef(), live=useRef(risk); live.current=risk;
 useEffect(()=>{
  let R;try{R=new THREE.WebGLRenderer({alpha:true,antialias:true})}catch(e){return}
  const box=el.current, scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(45,1,.1,100);
  cam.position.z=5; box.appendChild(R.domElement); R.setPixelRatio(Math.min(devicePixelRatio,2));
  const g=new THREE.Group(); scene.add(g);
  const geo=new THREE.IcosahedronGeometry(1.45,4);
  const mat=new THREE.MeshBasicMaterial({wireframe:true,transparent:true,opacity:.45});
  const dots=new THREE.PointsMaterial({size:.05});
  const core=new THREE.Mesh(new THREE.IcosahedronGeometry(.8,1),new THREE.MeshNormalMaterial({flatShading:true}));
  const outer=new THREE.Points(new THREE.IcosahedronGeometry(1.8,5),dots);
  g.add(new THREE.Mesh(geo,mat),outer,core);
  let mx=0,my=0,t=0,id; const target=new THREE.Color();
  const still=matchMedia("(prefers-reduced-motion: reduce)").matches;
  box.onpointermove=e=>{const b=box.getBoundingClientRect();mx=(e.clientX-b.left)/b.width-.5;my=(e.clientY-b.top)/b.height-.5};
  const size=()=>{R.setSize(box.clientWidth,box.clientHeight);cam.aspect=box.clientWidth/box.clientHeight;cam.updateProjectionMatrix()};
  size();addEventListener("resize",size);
  (function loop(){
   const p=live.current??0; target.set(live.current==null?"#8f86b8":new THREE.Color().setHSL((165-165*p)/360,.85,.6));
   mat.color.lerp(target,.05);dots.color.copy(mat.color);
   if(!still){t+=.02+p*.07;g.rotation.y+=.003+p*.012;core.rotation.x-=.01;g.scale.setScalar(1+Math.sin(t)*(.02+p*.05))}
   g.rotation.x+=(my*1.5-g.rotation.x)*.05;outer.rotation.y+=(mx*2-outer.rotation.y)*.05;
   R.render(scene,cam);id=requestAnimationFrame(loop)})();
  return()=>{cancelAnimationFrame(id);removeEventListener("resize",size);R.dispose();box.innerHTML=""}
 },[]);
 return html`<div id="orb" ref=${el} aria-hidden="true"></div>`;
}

function App(){
 const [v,setV]=useState(start),[res,setRes]=useState(null),[err,setErr]=useState("");
 useEffect(()=>{
  const c=new AbortController();
  const id=setTimeout(async()=>{
   try{
    const r=await fetch("/predict",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(v),signal:c.signal});
    const d=await r.json(); if(!r.ok)throw Error(d.error);
    setRes(d);setErr("");
   }catch(e){if(e.name!=="AbortError"){setRes(null);setErr(e.message)}}
  },250);
  return()=>{clearTimeout(id);c.abort()}
 },[v]);
 const set=(k,x)=>setV(o=>({...o,[k]:x})), p=res?res.probability:null;
 const field=([k,label,min,max,step])=>min===undefined
  ?html`<label key=${k}>${label}<select value=${v[k]} onChange=${e=>set(k,+e.target.value)}><option value="0">No</option><option value="1">Yes</option></select></label>`
  :html`<div key=${k}><label>${label}<input type="number" min=${min} max=${max} step=${step} value=${v[k]} onChange=${e=>set(k,e.target.value)}/></label>
   <input type="range" aria-label=${label} min=${min} max=${max} step=${step} value=${v[k]||min} onChange=${e=>set(k,+e.target.value)}/></div>`;
 return html`<main>
  <section class="stage"><h1>Diabetes risk check</h1><p>Move any slider and the result updates live.</p>
   <${Orb} risk=${p}/>
   <div aria-live="polite"><div class="score" style=${{color:colorFor(p)}}>${p==null?"--":(p*100).toFixed(1)+"%"}</div>
    <p>${err||(res?(res.prediction?"The model predicts diabetes.":"The model predicts no diabetes."):"Calculating")}</p></div>
   <small>This is a model estimate, not a diagnosis. Please see a doctor for testing.</small></section>
  <section>${Object.entries(GROUPS).map(([name,fs])=>html`<fieldset key=${name}><legend>${name}</legend>${fs.map(field)}</fieldset>`)}</section>
 </main>`;
}
ReactDOM.createRoot(document.getElementById("root")).render(html`<${App}/>`);
</script>
</body>
</html>
'''


@app.get("/")
def home():
    return PAGE


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object."), 400
    try:
        row = [float(data[name]) for name in FEATURES]
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Fill in every field with a number."), 400
    if not all(math.isfinite(v) and v >= 0 for v in row):
        return jsonify(error="Values must be zero or higher."), 400
    frame = pd.DataFrame([row], columns=FEATURES)
    prob = float(model.predict_proba(frame)[0][1])
    return jsonify(probability=prob, prediction=int(model.predict(frame)[0]))


if __name__ == "__main__":
    app.run(debug=False)