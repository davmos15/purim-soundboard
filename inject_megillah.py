#!/usr/bin/env python3
"""
Inject the Megillah reader feature into the existing index.html.
Adds CSS, HTML structure, JavaScript, and Megillah text data.
"""

import json, os

HTML_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "android", "app", "src", "main", "assets", "index.html")
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "megillah_data.json")

# ── Load Megillah data ──
with open(DATA_PATH, "r", encoding="utf-8") as f:
    megillah_json = f.read().strip()

# ── New CSS ──
MEGILLAH_CSS = """
/* ── Bottom Nav ── */
.bottom-nav{display:flex;position:sticky;bottom:0;z-index:20;background:#0a0a1af0;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-top:1px solid #ffffff15;padding:6px 0 env(safe-area-inset-bottom,8px)}
.bottom-nav-btn{flex:1;display:flex;flex-direction:column;align-items:center;gap:2px;padding:8px 4px;background:transparent;border:none;cursor:pointer;color:#666;transition:all 0.2s;font-family:'Fredoka',sans-serif}
.bottom-nav-btn.active{color:#FFD700}
.bottom-nav-icon{font-size:24px}
.bottom-nav-label{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px}

/* ── Megillah Container ── */
.megillah-container{display:none;flex-direction:column;flex:1;position:relative;z-index:1;--mg-bg:#1a1a2e;--mg-text:#e0e0e0;--mg-text-he:#f0e6d3;--mg-border:#333;--mg-header-bg:#0f0f23;--mg-haman:#ff4444;--mg-haman-bg:#ff444422;--mg-verse-num:#666;--mg-toolbar-bg:#0a0a1acc;--mg-btn-bg:#ffffff15;--mg-btn-border:#ffffff25;--mg-font-size:18px}
.megillah-container.light{--mg-bg:#faf8f0;--mg-text:#2c2c2c;--mg-text-he:#1a1a1a;--mg-border:#ddd;--mg-header-bg:#f0ead6;--mg-haman:#cc0000;--mg-haman-bg:#cc000018;--mg-verse-num:#999;--mg-toolbar-bg:#f0ead6ee;--mg-btn-bg:#00000010;--mg-btn-border:#00000020}

/* ── Megillah Toolbar ── */
.mg-toolbar{display:flex;align-items:center;justify-content:space-between;gap:6px;padding:8px 12px;background:var(--mg-toolbar-bg);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);position:sticky;top:0;z-index:10;flex-wrap:wrap}
.mg-toolbar-left,.mg-toolbar-right{display:flex;align-items:center;gap:6px}
.mg-btn{display:flex;align-items:center;justify-content:center;gap:3px;padding:7px 10px;border-radius:20px;background:var(--mg-btn-bg);border:1px solid var(--mg-btn-border);color:var(--mg-text);font-size:14px;font-family:'Fredoka',sans-serif;font-weight:600;cursor:pointer;transition:all 0.15s;white-space:nowrap}
.mg-btn:active{transform:scale(0.92);opacity:0.8}
.mg-btn-icon{font-size:18px}
.mg-sound-btn{background:linear-gradient(160deg,#FFD70033,#FFD70011);border-color:#FFD70055;color:#FFD700;font-size:20px;width:40px;height:40px;padding:0;border-radius:50%}
.mg-sound-btn:active{background:#FFD700cc}

/* ── Chapter Nav ── */
.mg-chapter-nav{display:flex;align-items:center;justify-content:center;gap:16px;padding:10px 12px;background:var(--mg-header-bg);border-bottom:1px solid var(--mg-border)}
.mg-nav-btn{width:36px;height:36px;border-radius:50%;background:var(--mg-btn-bg);border:1px solid var(--mg-btn-border);color:var(--mg-text);font-size:16px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all 0.15s}
.mg-nav-btn:active{transform:scale(0.9)}
.mg-nav-btn:disabled{opacity:0.3;cursor:default}
.mg-chapter-label{font-size:15px;font-weight:700;color:var(--mg-text);font-family:'Fredoka',sans-serif;letter-spacing:1px}

/* ── Verses ── */
.mg-verses{flex:1;overflow-y:auto;padding:12px;background:var(--mg-bg)}
.mg-verse{display:flex;gap:12px;padding:8px 4px;border-bottom:1px solid var(--mg-border);line-height:1.7}
.mg-verse-num{display:inline-block;min-width:22px;color:var(--mg-verse-num);font-size:12px;font-weight:700;font-family:'Fredoka',sans-serif;text-align:center;padding-top:3px;flex-shrink:0}
.mg-verse-he{flex:1;direction:rtl;text-align:right;font-family:'Noto Serif Hebrew','David','Times New Roman',serif;font-size:calc(var(--mg-font-size) * 1.1);color:var(--mg-text-he)}
.mg-verse-en{flex:1;font-family:'Fredoka',sans-serif;font-size:var(--mg-font-size);color:var(--mg-text)}
.mg-haman{color:var(--mg-haman);background:var(--mg-haman-bg);border-radius:3px;padding:0 2px;font-weight:700;cursor:pointer;transition:background 0.15s}
.mg-haman:active{background:var(--mg-haman);color:#fff}

/* ── Display Modes ── */
.mg-mode-hebrew .mg-verse-en{display:none}
.mg-mode-hebrew .mg-verse{justify-content:flex-end}
.mg-mode-english .mg-verse-he{display:none}

/* ── Settings Panel ── */
.mg-settings-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.6);z-index:100;justify-content:center;align-items:center}
.mg-settings-overlay.open{display:flex}
.mg-settings-panel{background:var(--mg-bg);border:1px solid var(--mg-border);border-radius:16px;padding:20px;width:90%;max-width:380px;max-height:80vh;overflow-y:auto}
.mg-settings-title{font-size:18px;font-weight:700;color:var(--mg-text);font-family:'Fredoka',sans-serif;margin-bottom:16px;text-align:center}
.mg-settings-section{margin-bottom:16px}
.mg-settings-label{font-size:13px;font-weight:700;color:var(--mg-verse-num);font-family:'Fredoka',sans-serif;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px}
.mg-settings-explainer{font-size:12px;color:var(--mg-verse-num);font-family:'Fredoka',sans-serif;line-height:1.4;margin-top:4px;padding:6px 8px;background:var(--mg-btn-bg);border-radius:8px}
.mg-radio-group{display:flex;flex-direction:column;gap:6px}
.mg-radio{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:10px;cursor:pointer;transition:background 0.15s;color:var(--mg-text);font-family:'Fredoka',sans-serif;font-size:14px;font-weight:600}
.mg-radio:hover{background:var(--mg-btn-bg)}
.mg-radio input{accent-color:#FFD700;width:16px;height:16px}
.mg-radio.active{background:var(--mg-btn-bg);border:1px solid #FFD70055}
.mg-settings-close{display:block;width:100%;padding:10px;margin-top:12px;border-radius:12px;background:linear-gradient(160deg,#FFD70033,#FFD70011);border:1px solid #FFD70055;color:#FFD700;font-size:15px;font-weight:700;font-family:'Fredoka',sans-serif;cursor:pointer;text-align:center}
.mg-settings-close:active{background:#FFD700cc;color:#000}
"""

# ── New HTML (injected before the footer) ──
MEGILLAH_HTML = """
  <!-- Megillah Reader -->
  <div class="megillah-container" id="megillahContainer">
    <div class="mg-toolbar" id="mgToolbar">
      <div class="mg-toolbar-left">
        <button class="mg-btn" onclick="mgChangeSize(-2)"><span class="mg-btn-icon">A</span>-</button>
        <button class="mg-btn" onclick="mgChangeSize(2)"><span class="mg-btn-icon">A</span>+</button>
        <button class="mg-btn" id="mgModeBtn" onclick="mgCycleMode()">Side</button>
      </div>
      <div class="mg-toolbar-right">
        <button class="mg-btn" id="mgThemeBtn" onclick="mgToggleTheme()">☀️</button>
        <button class="mg-btn" onclick="mgOpenSettings()">⚙️</button>
        <button class="mg-sound-btn" id="mgSoundBtn" onclick="playMegillahSound()">📯</button>
      </div>
    </div>
    <div class="mg-chapter-nav" id="mgChapterNav"></div>
    <div class="mg-verses" id="mgVerses"></div>
  </div>

  <!-- Megillah Settings Overlay -->
  <div class="mg-settings-overlay" id="mgSettingsOverlay" onclick="if(event.target===this)mgCloseSettings()">
    <div class="mg-settings-panel">
      <div class="mg-settings-title">Megillah Settings</div>

      <div class="mg-settings-section">
        <div class="mg-settings-label">Haman Highlighting</div>
        <div class="mg-radio-group" id="mgHamanRadios">
          <label class="mg-radio"><input type="radio" name="hamanMode" value="chabad" onchange="mgSetHaman('chabad')"> Chabad Custom</label>
          <label class="mg-radio"><input type="radio" name="hamanMode" value="all" onchange="mgSetHaman('all')"> All Mentions</label>
          <label class="mg-radio"><input type="radio" name="hamanMode" value="none" onchange="mgSetHaman('none')"> None</label>
        </div>
        <div class="mg-settings-explainer" id="mgHamanExplainer">
          Following the Chabad custom, Haman's name is only highlighted (and noise made) when it appears with a title — such as "Haman son of Hammedatha the Agagite" or "Haman, the enemy of the Jews." Plain mentions of "Haman" are not highlighted.
        </div>
      </div>

      <div class="mg-settings-section">
        <div class="mg-settings-label">Sound Button</div>
        <div class="mg-radio-group" id="mgSoundRadios">
          <label class="mg-radio"><input type="radio" name="soundMode" value="last" onchange="mgSetSoundMode('last')"> Last Used Sound</label>
          <label class="mg-radio"><input type="radio" name="soundMode" value="random" onchange="mgSetSoundMode('random')"> Random Sound</label>
        </div>
      </div>

      <button class="mg-settings-close" onclick="mgCloseSettings()">Done</button>
    </div>
  </div>

  <!-- Bottom Navigation -->
  <div class="bottom-nav" id="bottomNav">
    <button class="bottom-nav-btn active" id="navSoundboard" onclick="switchView('soundboard')">
      <span class="bottom-nav-icon">🔊</span>
      <span class="bottom-nav-label">Soundboard</span>
    </button>
    <button class="bottom-nav-btn" id="navMegillah" onclick="switchView('megillah')">
      <span class="bottom-nav-icon">📜</span>
      <span class="bottom-nav-label">Megillah</span>
    </button>
  </div>
"""

# ── New JavaScript ──
MEGILLAH_JS = """
// ===== MEGILLAH READER =====
const MEGILLAH = """ + megillah_json + """;

const MG_DEFAULTS = {fontSize:18,displayMode:'side',theme:'dark',hamanMode:'chabad',soundMode:'last',currentChapter:1};
let lastPlayedSoundId = null;

function mgGet(){try{return{...MG_DEFAULTS,...JSON.parse(localStorage.getItem('mgSettings'))};}catch(e){return{...MG_DEFAULTS};}}
function mgSave(partial){const s={...mgGet(),...partial};localStorage.setItem('mgSettings',JSON.stringify(s));return s;}

let currentView='soundboard';
function switchView(view){
  currentView=view;
  const sbEls=['tabs','gridContainer','startOverlay'];
  const mg=document.getElementById('megillahContainer');
  const ft=document.querySelector('.footer');
  if(view==='megillah'){
    sbEls.forEach(id=>{const el=document.getElementById(id);if(el)el.style.display='none';});
    mg.style.display='flex';
    if(ft)ft.style.display='none';
    renderMegillah();
    history.pushState({view:'megillah'},'','#megillah');
  }else{
    sbEls.forEach(id=>{const el=document.getElementById(id);if(el)el.style.display='';});
    mg.style.display='none';
    if(ft)ft.style.display='';
  }
  document.getElementById('navSoundboard').classList.toggle('active',view==='soundboard');
  document.getElementById('navMegillah').classList.toggle('active',view==='megillah');
}

window.addEventListener('popstate',()=>{if(currentView==='megillah')switchView('soundboard');});

function renderMegillah(){
  const s=mgGet();
  const container=document.getElementById('megillahContainer');
  container.classList.toggle('light',s.theme==='light');
  container.className=container.className.replace(/mg-mode-\\S+/g,'');
  if(s.displayMode==='hebrew')container.classList.add('mg-mode-hebrew');
  else if(s.displayMode==='english')container.classList.add('mg-mode-english');
  container.style.setProperty('--mg-font-size',s.fontSize+'px');

  // Update toolbar buttons
  const modeBtn=document.getElementById('mgModeBtn');
  modeBtn.textContent=s.displayMode==='side'?'Side-by-Side':s.displayMode==='hebrew'?'Hebrew':'English';
  document.getElementById('mgThemeBtn').textContent=s.theme==='dark'?'\\u2600\\uFE0F':'\\uD83C\\uDF19';

  // Render chapter nav
  renderChapterNav(s);

  // Render verses
  const ch=MEGILLAH.chapters[s.currentChapter-1];
  const versesEl=document.getElementById('mgVerses');
  versesEl.innerHTML='';
  ch.verses.forEach(v=>{
    const div=document.createElement('div');
    div.className='mg-verse';

    const numHe=document.createElement('span');
    numHe.className='mg-verse-num';
    numHe.textContent=v.verse;

    const heDiv=document.createElement('div');
    heDiv.className='mg-verse-he';
    heDiv.innerHTML=applyHaman(v.he,v.haman,'he',s.hamanMode);

    const numEn=document.createElement('span');
    numEn.className='mg-verse-num';
    numEn.textContent=v.verse;

    const enDiv=document.createElement('div');
    enDiv.className='mg-verse-en';
    enDiv.innerHTML=applyHaman(v.en,v.haman,'en',s.hamanMode);

    // Hebrew column: num + text
    const heCol=document.createElement('div');
    heCol.className='mg-verse-he';
    heCol.style.display='flex';
    heCol.style.gap='6px';
    const heText=document.createElement('span');
    heText.innerHTML=applyHaman(v.he,v.haman,'he',s.hamanMode);
    heText.style.flex='1';
    heCol.appendChild(heText);
    heCol.appendChild(numHe);

    // English column: num + text
    const enCol=document.createElement('div');
    enCol.className='mg-verse-en';
    enCol.style.display='flex';
    enCol.style.gap='6px';
    enCol.appendChild(numEn);
    const enText=document.createElement('span');
    enText.innerHTML=applyHaman(v.en,v.haman,'en',s.hamanMode);
    enText.style.flex='1';
    enCol.appendChild(enText);

    div.appendChild(heCol);
    div.appendChild(enCol);
    versesEl.appendChild(div);
  });

  // Update settings panel radios
  updateSettingsPanel(s);
}

function escHtml(t){return t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}

function applyHaman(text,hamanList,lang,mode){
  if(mode==='none'||!hamanList||hamanList.length===0)return escHtml(text);
  const prefix=lang==='he'?'he':'en';
  let mentions=hamanList.filter(h=>h[prefix+'_start']!==undefined);
  if(mode==='chabad')mentions=mentions.filter(h=>h.type==='titled');
  if(mentions.length===0)return escHtml(text);

  // Sort by start position descending
  const sorted=[...mentions].sort((a,b)=>b[prefix+'_start']-a[prefix+'_start']);
  let parts=[];
  let lastEnd=text.length;
  // Build from end to start
  for(const h of sorted){
    const s=h[prefix+'_start'],e=h[prefix+'_end'];
    if(e>lastEnd)continue;
    parts.unshift(escHtml(text.substring(e,lastEnd)));
    parts.unshift('<span class="mg-haman" onclick="playMegillahSound()">'+escHtml(text.substring(s,e))+'</span>');
    lastEnd=s;
  }
  parts.unshift(escHtml(text.substring(0,lastEnd)));
  return parts.join('');
}

function renderChapterNav(s){
  const nav=document.getElementById('mgChapterNav');
  const total=MEGILLAH.chapters.length;
  nav.innerHTML='<button class="mg-nav-btn" onclick="mgChangeChapter(-1)"'+(s.currentChapter<=1?' disabled':'')+'>&#9664;</button>'+
    '<span class="mg-chapter-label">Chapter '+s.currentChapter+' of '+total+'</span>'+
    '<button class="mg-nav-btn" onclick="mgChangeChapter(1)"'+(s.currentChapter>=total?' disabled':'')+'>&#9654;</button>';
}

function mgChangeChapter(delta){
  const s=mgGet();
  const nc=s.currentChapter+delta;
  if(nc<1||nc>MEGILLAH.chapters.length)return;
  mgSave({currentChapter:nc});
  renderMegillah();
  document.getElementById('mgVerses').scrollTop=0;
}

function mgChangeSize(delta){
  const s=mgGet();
  const ns=Math.min(28,Math.max(14,s.fontSize+delta));
  mgSave({fontSize:ns});
  document.getElementById('megillahContainer').style.setProperty('--mg-font-size',ns+'px');
}

function mgCycleMode(){
  const s=mgGet();
  const modes=['side','hebrew','english'];
  const next=modes[(modes.indexOf(s.displayMode)+1)%modes.length];
  mgSave({displayMode:next});
  renderMegillah();
}

function mgToggleTheme(){
  const s=mgGet();
  const next=s.theme==='dark'?'light':'dark';
  mgSave({theme:next});
  renderMegillah();
}

function mgOpenSettings(){document.getElementById('mgSettingsOverlay').classList.add('open');}
function mgCloseSettings(){document.getElementById('mgSettingsOverlay').classList.remove('open');renderMegillah();}

function mgSetHaman(mode){
  mgSave({hamanMode:mode});
  updateSettingsPanel(mgGet());
}
function mgSetSoundMode(mode){mgSave({soundMode:mode});}

function updateSettingsPanel(s){
  // Update radio buttons
  document.querySelectorAll('input[name="hamanMode"]').forEach(r=>{r.checked=r.value===s.hamanMode;r.closest('.mg-radio').classList.toggle('active',r.checked);});
  document.querySelectorAll('input[name="soundMode"]').forEach(r=>{r.checked=r.value===s.soundMode;r.closest('.mg-radio').classList.toggle('active',r.checked);});
  // Show/hide explainer
  const exp=document.getElementById('mgHamanExplainer');
  exp.style.display=s.hamanMode==='chabad'?'block':'none';
}

function playMegillahSound(){
  const s=mgGet();
  if(s.soundMode==='last'){
    const lastId=lastPlayedSoundId||localStorage.getItem('lastPlayedSoundId');
    if(lastId&&S[lastId]){playSound(lastId);return;}
  }
  // Random sound
  const ids=Object.keys(S);
  playSound(ids[Math.floor(Math.random()*ids.length)]);
}
"""

# ── Perform injection ──
print("Reading index.html...")
with open(HTML_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add CSS before </style>
print("Injecting CSS...")
content = content.replace("</style>", MEGILLAH_CSS + "\n</style>")

# 2. Add Google Font for Hebrew
print("Adding Hebrew font...")
old_import = "@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;600;700&family=Press+Start+2P&display=swap');"
new_import = "@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;600;700&family=Noto+Serif+Hebrew:wght@400;700&family=Press+Start+2P&display=swap');"
content = content.replace(old_import, new_import)

# 3. Add HTML before the footer
print("Injecting HTML...")
content = content.replace(
    '<div class="footer"><p>חג פורים שמח! 🎉</p></div>',
    MEGILLAH_HTML + '\n  <div class="footer"><p>חג פורים שמח! 🎉</p></div>'
)

# 4. Add JavaScript - add tracking to existing playSound, then add Megillah JS
print("Injecting JavaScript...")
# Add lastPlayedSoundId tracking to playSound
old_play = "if (!S[id] || isMuted) return;"
new_play = "if (!S[id] || isMuted) return;\n  lastPlayedSoundId = id; try{localStorage.setItem('lastPlayedSoundId',id);}catch(e){}"
content = content.replace(old_play, new_play)

# Add Megillah JS before the closing </script>
content = content.replace("</script>", MEGILLAH_JS + "\n</script>")

# 5. Write output
print("Writing updated index.html...")
with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(content)

size_mb = os.path.getsize(HTML_PATH) / (1024 * 1024)
print(f"Done! File size: {size_mb:.1f} MB")

# 6. Copy to build directory
build_path = os.path.join(os.path.dirname(HTML_PATH), "..", "..", "build",
                          "intermediates", "assets", "debug", "mergeDebugAssets", "index.html")
build_path = os.path.normpath(build_path)
if os.path.exists(os.path.dirname(build_path)):
    import shutil
    shutil.copy(HTML_PATH, build_path)
    print(f"Copied to build directory")
