const HIGH = ["chest pain","shortness of breath","difficulty breathing","severe headache","fainting","loss of consciousness","confusion","slurred speech","weakness on one side","seizure","coughing blood","blood in stool"];
const MODERATE = ["fever","persistent cough","vomiting","diarrhea","abdominal pain","dizziness","dehydration","wheezing","rash","severe fatigue"];
const LOW = ["headache","cough","sore throat","runny nose","nausea","fatigue","body ache","body aches","back pain","joint pain"];
const NEGATIONS = new Set(["no","not","never","without","denies","denied","negative"]);
const LEXICON = [...new Set([...HIGH,...MODERATE,...LOW])].sort((a,b)=>b.split(" ").length-a.split(" ").length);
const sample = "Patient reports fever, persistent cough, fatigue, and mild shortness of breath for three days. No chest pain.";
const input = document.querySelector("#medicalInput");
const charCount = document.querySelector("#charCount");

function escapeRegex(value){ return value.replace(/[.*+?^${}()|[\]\\]/g,"\\$&"); }
function riskFor(symptom){ return HIGH.includes(symptom)?"High":MODERATE.includes(symptom)?"Moderate":"Low"; }
function evidenceFor(text,symptom){
  const sentence = text.match(new RegExp(`[^.!?]*\\b${escapeRegex(symptom)}\\b[^.!?]*[.!?]?`,"i"));
  return sentence ? sentence[0].trim() : text;
}
function isNegated(text,start){
  const words=text.slice(Math.max(0,start-45),start).split(/\s+/).slice(-5);
  return words.some(word=>NEGATIONS.has(word.replace(/[.,;:]/g,"").toLowerCase()));
}
function assess(text){
  const normalized=text.toLowerCase(); const occupied=[]; const symptoms=[];
  LEXICON.forEach(symptom=>{
    const regex=new RegExp(`\\b${escapeRegex(symptom)}\\b`,"gi"); let match;
    while((match=regex.exec(normalized))!==null){
      const start=match.index,end=start+match[0].length;
      if(occupied.some(span=>start<span.end&&span.start<end)) continue;
      symptoms.push({symptom,risk:riskFor(symptom),negated:isNegated(normalized,start),evidence:evidenceFor(text,symptom),start});
      occupied.push({start,end});
    }
  });
  symptoms.sort((a,b)=>a.start-b.start);
  const active=new Set(symptoms.filter(item=>!item.negated).map(item=>item.symptom));
  let risk="Low";
  if(HIGH.some(item=>active.has(item)) || MODERATE.filter(item=>active.has(item)).length>=2) risk="High";
  else if(MODERATE.some(item=>active.has(item))) risk="Moderate";
  else if(LOW.some(item=>active.has(item)) && /\b(severe|intense|unbearable|crushing|worst)\b/.test(normalized)) risk="Moderate";
  const recommendation=risk==="High"?"Seek urgent medical evaluation, especially if symptoms are sudden, severe, or worsening.":risk==="Moderate"?"Schedule a clinical consultation soon and monitor for escalation.":"Monitor symptoms and consider routine medical advice if they persist.";
  return {risk,recommendation,symptoms};
}
function render(){
  const text=input.value.trim();
  if(!text){ input.focus(); input.setAttribute("aria-invalid","true"); return; }
  input.removeAttribute("aria-invalid"); const result=assess(text);
  document.querySelector("#emptyState").classList.add("hidden"); document.querySelector("#results").classList.remove("hidden");
  const riskCard=document.querySelector("#riskCard"); riskCard.className=`risk-card ${result.risk.toLowerCase()}`;
  document.querySelector("#riskValue").textContent=result.risk;
  document.querySelector("#riskBadge").textContent={High:"High priority",Moderate:"Review soon",Low:"Routine monitoring"}[result.risk];
  document.querySelector("#recommendation").textContent=result.recommendation;
  document.querySelector("#symptomCount").textContent=`${result.symptoms.length} found`;
  const list=document.querySelector("#symptomList"); list.replaceChildren();
  if(!result.symptoms.length){ const empty=document.createElement("div"); empty.className="symptom-item"; empty.innerHTML="<strong>No known symptoms detected</strong><p>Try adding more detail to the complaint.</p>"; list.append(empty); }
  result.symptoms.forEach(item=>{
    const row=document.createElement("div"); row.className="symptom-item";
    const name=document.createElement("strong"); name.textContent=item.symptom;
    const tag=document.createElement("span"); tag.className=`tag ${item.negated?"negated":item.risk.toLowerCase()}`; tag.textContent=item.negated?"Negated":item.risk;
    const evidence=document.createElement("p"); evidence.textContent=item.evidence;
    row.append(name,tag,evidence); list.append(row);
  });
  if(innerWidth<800) document.querySelector("#resultsPanel").scrollIntoView({behavior:"smooth",block:"start"});
}
function updateCount(){ charCount.textContent=`${input.value.length} / 3000`; }
document.querySelector("#analyzeButton").addEventListener("click",render);
document.querySelector("#sampleButton").addEventListener("click",()=>{input.value=sample;updateCount();input.focus();});
document.querySelector("#clearButton").addEventListener("click",()=>{input.value="";updateCount();document.querySelector("#results").classList.add("hidden");document.querySelector("#emptyState").classList.remove("hidden");input.focus();});
input.addEventListener("input",updateCount); input.addEventListener("keydown",event=>{if((event.ctrlKey||event.metaKey)&&event.key==="Enter")render();}); updateCount();
