#!/usr/bin/env python3
"""
Fix Megillah reader issues:
1. Move sound button to top controls row, show sound name
2. Fix Hebrew/side-by-side/English toggle + Hebrew on right
3. Clean &nbsp; and &thinsp; from Megillah text data
4. Settings panel full background
5. Sound options: Random, Select Sound, Select Sounds (multi), Select Category
"""

import json, os, re

HTML_PATH = os.path.join("android", "app", "src", "main", "assets", "index.html")

with open(HTML_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# ═══════════════════════════════════════════════════════════════════════
# FIX 3: Clean HTML entities from Megillah data
# ═══════════════════════════════════════════════════════════════════════
print("Fix 3: Cleaning HTML entities from Megillah text...")
# Find and parse the MEGILLAH JSON, clean it, and re-serialize
mg_start = content.find('const MEGILLAH = ') + len('const MEGILLAH = ')
# The JSON ends at the next semicolon that's followed by a newline
mg_end = content.find(';\n', mg_start)
mg_json_str = content[mg_start:mg_end]

mg_data = json.loads(mg_json_str)
cleaned = 0
for ch in mg_data["chapters"]:
    for v in ch["verses"]:
        for key in ["he", "en"]:
            old = v[key]
            new = old.replace("&nbsp;", " ").replace("&thinsp;", "").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
            # Also clean any remaining HTML tags that slipped through
            new = re.sub(r'<[^>]+>', '', new)
            # Normalize multiple spaces
            new = re.sub(r'  +', ' ', new).strip()
            if new != old:
                cleaned += 1
                v[key] = new
                # Recalculate Haman offsets for this verse
                if "haman" in v and v["haman"]:
                    prefix = "he" if key == "he" else "en"
                    for h in v["haman"]:
                        s_key = f"{prefix}_start"
                        e_key = f"{prefix}_end"
                        if s_key in h:
                            # Re-find the Haman mention in cleaned text
                            pass  # We'll rebuild offsets below

# Rebuild Haman offsets on cleaned text
HE_HAMAN = r'הָמָ[ן\u0591-\u05AF]+'
EN_HAMAN = r'Haman'
HE_TITLED = [
    r'הָמָ[ן\u0591-\u05AF]+[\s\u0591-\u05AF]*בֶּ[ן\u0591-\u05AF]+[\s\S]*?הַמְּדָתָ[א\u0591-\u05AF]*(?:[\s\u0591-\u05AF]*הָאֲגָגִ[י\u0591-\u05AF]*)?(?:[\s\S]*?(?:צ[ֹוֹ]רֵ[ר\u0591-\u05AF]*|צוֹרֵ[ר\u0591-\u05AF]*)\s+הַיְּהוּדִ[ים\u0591-\u05AF]*)?',
    r'הָמָ[ן\u0591-\u05AF]+[\s\u0591-\u05AF]*הָאֲגָגִ[י\u0591-\u05AF]*',
    r'הָמָ[ן\u0591-\u05AF]+[\s\u0591-\u05AF]*הָרָ[ע\u0591-\u05AF]*',
]
EN_TITLED = [
    r'Haman[\s,]+(?:the\s+)?son\s+of\s+Hammedatha(?:\s+the\s+Agagite)?(?:[,\s]+the\s+(?:enemy|adversary|foe)\s+of\s+(?:the\s+|all\s+(?:the\s+)?)Jews)?',
    r'Haman\s+the\s+Agagite',
    r'Haman[,\s]+the\s+(?:enemy|adversary|foe)\s+of\s+(?:the\s+|all\s+(?:the\s+)?)Jews',
    r'Haman\s+the\s+wicked',
]

for ch in mg_data["chapters"]:
    for v in ch["verses"]:
        he = v["he"]
        en = v["en"]

        # Find Hebrew titled spans
        he_titled_spans = set()
        for pat in HE_TITLED:
            for m in re.finditer(pat, he):
                he_titled_spans.add((m.start(), m.end()))

        # Find all Hebrew Haman mentions
        he_mentions = []
        for m in re.finditer(HE_HAMAN, he):
            is_titled = any(ts <= m.start() and m.end() <= te for ts, te in he_titled_spans)
            if is_titled:
                for ts, te in he_titled_spans:
                    if ts <= m.start() and m.end() <= te:
                        he_mentions.append({"type": "titled", "he_start": ts, "he_end": te})
                        break
            else:
                he_mentions.append({"type": "plain", "he_start": m.start(), "he_end": m.end()})

        # Deduplicate
        seen = set()
        he_deduped = []
        for h in he_mentions:
            key = (h["he_start"], h["he_end"])
            if key not in seen:
                seen.add(key)
                he_deduped.append(h)

        # Find English titled spans
        en_titled_spans = set()
        for pat in EN_TITLED:
            for m in re.finditer(pat, en, re.IGNORECASE):
                en_titled_spans.add((m.start(), m.end()))

        # Find all English Haman mentions
        en_mentions = []
        for m in re.finditer(EN_HAMAN, en):
            is_titled = any(ts <= m.start() and m.end() <= te for ts, te in en_titled_spans)
            if is_titled:
                for ts, te in en_titled_spans:
                    if ts <= m.start() and m.end() <= te:
                        en_mentions.append({"type": "titled", "en_start": ts, "en_end": te})
                        break
            else:
                en_mentions.append({"type": "plain", "en_start": m.start(), "en_end": m.end()})

        seen = set()
        en_deduped = []
        for h in en_mentions:
            key = (h["en_start"], h["en_end"])
            if key not in seen:
                seen.add(key)
                en_deduped.append(h)

        # Merge
        merged = []
        for i in range(max(len(he_deduped), len(en_deduped))):
            entry = {}
            if i < len(he_deduped):
                entry["type"] = he_deduped[i]["type"]
                entry["he_start"] = he_deduped[i]["he_start"]
                entry["he_end"] = he_deduped[i]["he_end"]
            if i < len(en_deduped):
                if "type" not in entry:
                    entry["type"] = en_deduped[i]["type"]
                elif en_deduped[i]["type"] == "titled":
                    entry["type"] = "titled"
                entry["en_start"] = en_deduped[i]["en_start"]
                entry["en_end"] = en_deduped[i]["en_end"]
            if entry:
                merged.append(entry)

        if merged:
            v["haman"] = merged
        elif "haman" in v:
            del v["haman"]

# Re-serialize and replace
new_mg_json = json.dumps(mg_data, ensure_ascii=False, separators=(",", ":"))
content = content[:mg_start] + new_mg_json + content[mg_end:]
print(f"  Cleaned {cleaned} text fields, rebuilt all Haman offsets")

# ═══════════════════════════════════════════════════════════════════════
# FIX 1: Move sound button to top controls, show sound name
# ═══════════════════════════════════════════════════════════════════════
print("Fix 1: Moving sound button to top controls...")

# Add a megillah sound button to top-controls (hidden by default, shown in megillah view)
old_top_controls = '''<div class="top-controls">
    <button class="ctrl-btn mute-btn" id="muteBtn" onclick="toggleMute()">🔇 MUTE</button>
    <button class="ctrl-btn stop-btn" id="stopBtn" onclick="stopAll()">📜 STOP</button>
  </div>'''

new_top_controls = '''<div class="top-controls">
    <button class="ctrl-btn mute-btn" id="muteBtn" onclick="toggleMute()">🔇 MUTE</button>
    <button class="ctrl-btn stop-btn" id="stopBtn" onclick="stopAll()">📜 STOP</button>
    <button class="ctrl-btn mg-top-sound-btn" id="mgTopSoundBtn" onclick="playMegillahSound()" style="display:none">📯 SOUND</button>
  </div>'''
content = content.replace(old_top_controls, new_top_controls)

# Remove the sound button from the megillah toolbar
old_toolbar_right = '''<div class="mg-toolbar-right">
        <button class="mg-btn" id="mgThemeBtn" onclick="mgToggleTheme()">☀️</button>
        <button class="mg-btn" onclick="mgOpenSettings()">⚙️</button>
        <button class="mg-sound-btn" id="mgSoundBtn" onclick="playMegillahSound()">📯</button>
      </div>'''
new_toolbar_right = '''<div class="mg-toolbar-right">
        <button class="mg-btn" id="mgThemeBtn" onclick="mgToggleTheme()">☀️</button>
        <button class="mg-btn" onclick="mgOpenSettings()">⚙️</button>
      </div>'''
content = content.replace(old_toolbar_right, new_toolbar_right)

# Add CSS for the top sound button
mg_top_sound_css = """
.mg-top-sound-btn{background:linear-gradient(160deg,#FFD70033,#FFD70011);border-color:#FFD70055;color:#FFD700;box-shadow:0 4px 15px rgba(255,215,0,0.2);font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:160px}
.mg-top-sound-btn:active{background:#FFD700cc;color:#000}
"""
content = content.replace("/* ── Bottom Nav ── */", mg_top_sound_css + "/* ── Bottom Nav ── */")

# Update switchView to show/hide the top sound button
old_switch_sb = "sbEls.forEach(id=>{const el=document.getElementById(id);if(el)el.style.display='';});"
new_switch_sb = "sbEls.forEach(id=>{const el=document.getElementById(id);if(el)el.style.display='';});document.getElementById('mgTopSoundBtn').style.display='none';"
# Only replace the second occurrence (in the else branch)
first_idx = content.find(old_switch_sb)
second_idx = content.find(old_switch_sb, first_idx + 1)
if second_idx > 0:
    content = content[:second_idx] + new_switch_sb + content[second_idx + len(old_switch_sb):]

old_switch_mg = "mg.style.display='flex';"
new_switch_mg = "mg.style.display='flex';document.getElementById('mgTopSoundBtn').style.display='';"
content = content.replace(old_switch_mg, new_switch_mg, 1)

# Update playMegillahSound to show sound name on button + update playSound to track name
# Find the sound name from CATEGORIES
old_playMegillah = """function playMegillahSound(){
  const s=mgGet();
  if(s.soundMode==='last'){
    const lastId=lastPlayedSoundId||localStorage.getItem('lastPlayedSoundId');
    if(lastId&&S[lastId]){playSound(lastId);return;}
  }
  // Random sound
  const ids=Object.keys(S);
  playSound(ids[Math.floor(Math.random()*ids.length)]);
}"""

new_playMegillah = """function getSoundName(id){
  for(const cat of CATEGORIES){
    for(const s of cat.sounds){
      if(s.id===id)return s.emoji+' '+s.name;
    }
  }
  return '📯 Sound';
}

function updateMgSoundBtn(id){
  const btn=document.getElementById('mgTopSoundBtn');
  if(btn)btn.textContent=getSoundName(id);
}

function playMegillahSound(){
  const s=mgGet();
  let id=null;
  if(s.soundMode==='random'){
    const ids=Object.keys(S);
    id=ids[Math.floor(Math.random()*ids.length)];
  }else if(s.soundMode==='select_one'&&s.selectedSound&&S[s.selectedSound]){
    id=s.selectedSound;
  }else if(s.soundMode==='select_multi'&&s.selectedSounds&&s.selectedSounds.length>0){
    const pool=s.selectedSounds.filter(sid=>S[sid]);
    if(pool.length>0)id=pool[Math.floor(Math.random()*pool.length)];
  }else if(s.soundMode==='select_category'&&s.selectedCategory){
    const cat=CATEGORIES.find(c=>c.id===s.selectedCategory);
    if(cat&&cat.sounds.length>0){
      const snd=cat.sounds[Math.floor(Math.random()*cat.sounds.length)];
      id=snd.id;
      // Resolve random groups
      if(typeof RANDOM_GROUPS!=='undefined'&&RANDOM_GROUPS[id]){
        id=RANDOM_GROUPS[id][Math.floor(Math.random()*RANDOM_GROUPS[id].length)];
      }
    }
  }
  if(!id){
    const ids=Object.keys(S);
    id=ids[Math.floor(Math.random()*ids.length)];
  }
  updateMgSoundBtn(id);
  playSound(id);
}"""
content = content.replace(old_playMegillah, new_playMegillah)

# ═══════════════════════════════════════════════════════════════════════
# FIX 2: Fix display mode toggle + Hebrew on right in side-by-side
# ═══════════════════════════════════════════════════════════════════════
print("Fix 2: Fixing display mode toggle and Hebrew position...")

# The issue is the CSS class-based approach with inline styles may conflict.
# The mg-verse-he and mg-verse-en are being created with inline style display:flex
# which overrides the CSS display:none for mode toggling.
# Fix: Don't use inline styles on the column divs, use proper class-based approach.

# Replace the verse rendering code
old_verse_render = """ch.verses.forEach(v=>{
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
  }"""

# New verse render: English first (left), Hebrew second (right) for side-by-side
# Use classes not inline styles so CSS display:none works
new_verse_render = """ch.verses.forEach(v=>{
    const div=document.createElement('div');
    div.className='mg-verse';

    // English column (left in side-by-side)
    const enCol=document.createElement('div');
    enCol.className='mg-verse-en mg-col';
    enCol.innerHTML='<span class="mg-verse-num">'+v.verse+'</span><span class="mg-col-text">'+applyHaman(v.en,v.haman,'en',s.hamanMode)+'</span>';

    // Hebrew column (right in side-by-side)
    const heCol=document.createElement('div');
    heCol.className='mg-verse-he mg-col';
    heCol.innerHTML='<span class="mg-col-text">'+applyHaman(v.he,v.haman,'he',s.hamanMode)+'</span><span class="mg-verse-num">'+v.verse+'</span>';

    div.appendChild(enCol);
    div.appendChild(heCol);
    versesEl.appendChild(div);
  }"""
content = content.replace(old_verse_render, new_verse_render)

# Update CSS for proper column layout
old_verse_css = ".mg-verse{display:flex;gap:12px;padding:8px 4px;border-bottom:1px solid var(--mg-border);line-height:1.7}"
new_verse_css = ".mg-verse{display:flex;gap:12px;padding:8px 4px;border-bottom:1px solid var(--mg-border);line-height:1.7;flex-direction:row}"
content = content.replace(old_verse_css, new_verse_css)

# Add mg-col class for flex layout inside columns
col_css = """
.mg-col{display:flex;gap:6px;align-items:flex-start}
.mg-col-text{flex:1}
"""
# Fix the mode CSS to use !important to override
old_mode_he = ".mg-mode-hebrew .mg-verse-en{display:none}"
new_mode_he = ".mg-mode-hebrew .mg-verse-en{display:none!important}\n.mg-mode-hebrew .mg-verse{justify-content:flex-end}" + col_css
content = content.replace(old_mode_he, new_mode_he)

old_mode_en = ".mg-mode-english .mg-verse-he{display:none}"
new_mode_en = ".mg-mode-english .mg-verse-he{display:none!important}"
content = content.replace(old_mode_en, new_mode_en)

# ═══════════════════════════════════════════════════════════════════════
# FIX 4: Settings panel full opaque background
# ═══════════════════════════════════════════════════════════════════════
print("Fix 4: Making settings panel fully opaque...")

old_settings_overlay = ".mg-settings-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.6);z-index:100;justify-content:center;align-items:center}"
new_settings_overlay = ".mg-settings-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.85);z-index:100;justify-content:center;align-items:center}"
content = content.replace(old_settings_overlay, new_settings_overlay)

old_settings_panel = ".mg-settings-panel{background:var(--mg-bg);border:1px solid var(--mg-border);border-radius:16px;padding:20px;width:90%;max-width:380px;max-height:80vh;overflow-y:auto}"
new_settings_panel = ".mg-settings-panel{background:#1a1a2e;border:1px solid #444;border-radius:16px;padding:20px;width:90%;max-width:380px;max-height:80vh;overflow-y:auto;color:#e0e0e0}"
content = content.replace(old_settings_panel, new_settings_panel)

# ═══════════════════════════════════════════════════════════════════════
# FIX 5: New sound options in settings
# ═══════════════════════════════════════════════════════════════════════
print("Fix 5: Updating sound options in settings...")

# Update defaults to include new fields
old_defaults = "const MG_DEFAULTS = {fontSize:18,displayMode:'side',theme:'dark',hamanMode:'chabad',soundMode:'last',currentChapter:1};"
new_defaults = "const MG_DEFAULTS = {fontSize:18,displayMode:'side',theme:'dark',hamanMode:'chabad',soundMode:'random',selectedSound:null,selectedSounds:[],selectedCategory:null,currentChapter:1};"
content = content.replace(old_defaults, new_defaults)

# Replace the sound settings HTML section
old_sound_section = """<div class="mg-settings-section">
        <div class="mg-settings-label">Sound Button</div>
        <div class="mg-radio-group" id="mgSoundRadios">
          <label class="mg-radio"><input type="radio" name="soundMode" value="last" onchange="mgSetSoundMode('last')"> Last Used Sound</label>
          <label class="mg-radio"><input type="radio" name="soundMode" value="random" onchange="mgSetSoundMode('random')"> Random Sound</label>
        </div>
      </div>"""

new_sound_section = """<div class="mg-settings-section">
        <div class="mg-settings-label">Sound Button</div>
        <div class="mg-radio-group" id="mgSoundRadios">
          <label class="mg-radio"><input type="radio" name="soundMode" value="random" onchange="mgSetSoundMode('random')"> Random Sound</label>
          <label class="mg-radio"><input type="radio" name="soundMode" value="select_one" onchange="mgSetSoundMode('select_one')"> Select Sound</label>
          <label class="mg-radio"><input type="radio" name="soundMode" value="select_multi" onchange="mgSetSoundMode('select_multi')"> Select Sounds</label>
          <label class="mg-radio"><input type="radio" name="soundMode" value="select_category" onchange="mgSetSoundMode('select_category')"> Select Category</label>
        </div>
        <div id="mgSoundPicker" style="display:none;margin-top:10px"></div>
      </div>"""
content = content.replace(old_sound_section, new_sound_section)

# Replace updateSettingsPanel and mgSetSoundMode
old_updateSettings = """function updateSettingsPanel(s){
  // Update radio buttons
  document.querySelectorAll('input[name="hamanMode"]').forEach(r=>{r.checked=r.value===s.hamanMode;r.closest('.mg-radio').classList.toggle('active',r.checked);});
  document.querySelectorAll('input[name="soundMode"]').forEach(r=>{r.checked=r.value===s.soundMode;r.closest('.mg-radio').classList.toggle('active',r.checked);});
  // Show/hide explainer
  const exp=document.getElementById('mgHamanExplainer');
  exp.style.display=s.hamanMode==='chabad'?'block':'none';
}"""

new_updateSettings = """function updateSettingsPanel(s){
  document.querySelectorAll('input[name="hamanMode"]').forEach(r=>{r.checked=r.value===s.hamanMode;r.closest('.mg-radio').classList.toggle('active',r.checked);});
  document.querySelectorAll('input[name="soundMode"]').forEach(r=>{r.checked=r.value===s.soundMode;r.closest('.mg-radio').classList.toggle('active',r.checked);});
  const exp=document.getElementById('mgHamanExplainer');
  exp.style.display=s.hamanMode==='chabad'?'block':'none';
  renderSoundPicker(s);
}

function renderSoundPicker(s){
  const picker=document.getElementById('mgSoundPicker');
  if(s.soundMode==='select_one'){
    picker.style.display='block';
    let html='<div class="mg-settings-label" style="margin-bottom:6px">Choose a sound:</div><div style="max-height:200px;overflow-y:auto;display:flex;flex-direction:column;gap:4px">';
    CATEGORIES.forEach(cat=>{
      cat.sounds.forEach(snd=>{
        const sel=s.selectedSound===snd.id?'active':'';
        html+='<div class="mg-radio '+sel+'" onclick="mgPickSound(\\''+snd.id+'\\')"><span>'+snd.emoji+'</span> '+snd.name+'</div>';
      });
    });
    html+='</div>';
    picker.innerHTML=html;
  }else if(s.soundMode==='select_multi'){
    picker.style.display='block';
    const selected=s.selectedSounds||[];
    let html='<div class="mg-settings-label" style="margin-bottom:6px">Choose sounds (tap to toggle):</div><div style="max-height:200px;overflow-y:auto;display:flex;flex-direction:column;gap:4px">';
    CATEGORIES.forEach(cat=>{
      cat.sounds.forEach(snd=>{
        const sel=selected.includes(snd.id)?'active':'';
        html+='<div class="mg-radio '+sel+'" onclick="mgToggleSound(\\''+snd.id+'\\')"><span>'+snd.emoji+'</span> '+snd.name+'</div>';
      });
    });
    html+='</div>';
    picker.innerHTML=html;
  }else if(s.soundMode==='select_category'){
    picker.style.display='block';
    let html='<div class="mg-settings-label" style="margin-bottom:6px">Choose a category:</div><div style="display:flex;flex-direction:column;gap:4px">';
    CATEGORIES.forEach(cat=>{
      const sel=s.selectedCategory===cat.id?'active':'';
      html+='<div class="mg-radio '+sel+'" onclick="mgPickCategory(\\''+cat.id+'\\')"><span>'+cat.icon+'</span> '+cat.name+'</div>';
    });
    html+='</div>';
    picker.innerHTML=html;
  }else{
    picker.style.display='none';
    picker.innerHTML='';
  }
}

function mgPickSound(id){mgSave({selectedSound:id});updateSettingsPanel(mgGet());}
function mgToggleSound(id){
  const s=mgGet();
  let sel=s.selectedSounds||[];
  if(sel.includes(id))sel=sel.filter(x=>x!==id);else sel.push(id);
  mgSave({selectedSounds:sel});updateSettingsPanel(mgGet());
}
function mgPickCategory(id){mgSave({selectedCategory:id});updateSettingsPanel(mgGet());}"""
content = content.replace(old_updateSettings, new_updateSettings)

old_setSoundMode = "function mgSetSoundMode(mode){mgSave({soundMode:mode});}"
new_setSoundMode = "function mgSetSoundMode(mode){mgSave({soundMode:mode});updateSettingsPanel(mgGet());}"
content = content.replace(old_setSoundMode, new_setSoundMode)

# ═══════════════════════════════════════════════════════════════════════
# Write output
# ═══════════════════════════════════════════════════════════════════════
print("Writing updated file...")
with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(content)

size_mb = os.path.getsize(HTML_PATH) / (1024 * 1024)
print(f"Done! File size: {size_mb:.1f} MB")

# Copy to build
import shutil
build_path = os.path.join("android", "app", "build", "intermediates", "assets",
                          "debug", "mergeDebugAssets", "index.html")
if os.path.exists(os.path.dirname(build_path)):
    shutil.copy(HTML_PATH, build_path)
    print("Copied to build directory")
