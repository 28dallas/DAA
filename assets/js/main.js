// Set API_BASE to your backend, e.g. "https://api.dreamsaliveafrica.org". Forms POST JSON (or FormData with files) to API_BASE + /api/<form-name>/
const API_BASE="";
document.getElementById("yr").textContent=new Date().getFullYear();
const b=document.querySelector(".burger"),n=document.getElementById("nav");
b.addEventListener("click",()=>{const o=n.classList.toggle("open");b.setAttribute("aria-expanded",o)});
const siteHeader=document.querySelector(".top");const sc=()=>siteHeader.classList.toggle("sc",scrollY>8);sc();addEventListener("scroll",sc,{passive:true});
const slides=[...document.querySelectorAll(".hero-slide")];
if(slides.length>1&&!(window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches)){
 let active=0;
 setInterval(()=>{slides[active].classList.remove("is-active");active=(active+1)%slides.length;slides[active].classList.add("is-active")},5500);
}
document.querySelectorAll("form.form").forEach(f=>f.addEventListener("submit",async e=>{
 e.preventDefault();const m=f.querySelector(".msg");m.className="msg";
 if(!f.checkValidity()){f.reportValidity();m.textContent="Please complete the highlighted fields.";m.classList.add("err");return}
 const url=(API_BASE||"")+"/api/"+f.dataset.name+"/";const fd=new FormData(f);
 if(!API_BASE){m.textContent="Form is working. Set API_BASE in assets/js/main.js to send it to your backend.";m.classList.add("ok");return}
 try{const r=await fetch(url,{method:"POST",body:fd});if(!r.ok)throw 0;f.reset();m.textContent="Thank you. We have received your message and will reply soon.";m.classList.add("ok")}
 catch(_){m.textContent="We could not send this. Please try again or email info@dreamsaliveafrica.org.";m.classList.add("err")}}));
