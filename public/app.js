const $=id=>document.getElementById(id);const root=document.documentElement;
function setTheme(theme) {
  root.dataset.theme = theme;
  $('theme').textContent = theme === 'dark' ? 'Use light theme' : 'Use dark theme';
}
let initialTheme = 'dark';
try {
  if (localStorage.getItem('doctor-theme') === 'light') initialTheme = 'light';
} catch {
  // Storage may be disabled in embedded browsers.
}
setTheme(initialTheme);
$('theme').onclick = () => {
  setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark');
  try {
    localStorage.setItem('doctor-theme', root.dataset.theme);
  } catch {
    // Keep the active theme for this page even if preferences cannot persist.
  }
};
let findings=null;function clear(){findings=null;$('export').disabled=true;$('results').replaceChildren()}$('code').oninput=clear;$('file').onchange=async()=>{clear();const f=$('file').files[0];if(f){if(f.size>100000){$('status').textContent='File too large';return}$('code').value=await f.text()}};$('run').onclick=async()=>{clear();const code=$('code').value;if(!code.trim()){ $('status').textContent='Enter Python source';return }$('run').disabled=$('code').disabled=$('file').disabled=true;try{const r=await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code})});const data=await r.json();if(!r.ok)throw Error(data.error||'Analysis failed');findings=data.findings;for(const f of findings){const a=document.createElement('article');a.textContent='Line '+f.line+' · '+f.rule+' — '+f.message;$('results').append(a)}$('status').textContent=findings.length+' findings from supported rules';$('export').disabled=false}catch(e){$('status').textContent=e.message}finally{$('run').disabled=$('code').disabled=$('file').disabled=false}};$('export').onclick=()=>{const u=URL.createObjectURL(new Blob([JSON.stringify(findings,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='code-report.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)};