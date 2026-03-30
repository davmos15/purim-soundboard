#!/usr/bin/env python3
"""Build the final Purim Soundboard HTML with all sounds embedded."""

import os
import json
import base64

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")

def build_base64_sounds():
    sounds = {}
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if f.endswith(".mp3") and not f.endswith("_raw.mp3"):
            sid = f[:-4]
            with open(os.path.join(OUTPUT_DIR, f), "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            sounds[sid] = f"data:audio/mp3;base64,{b64}"
    return sounds

def build_html(sounds_dict):
    js_sounds = json.dumps(sounds_dict, separators=(",", ":"))

    # Using single braces for JS and doubling only for Python f-string escaping
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no, maximum-scale=1.0">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#0a0a1a">
<title>BOO HAMAN! Purim Soundboard</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;600;700&family=Press+Start+2P&display=swap');
*{{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}}
body{{background:#0a0a1a;font-family:'Fredoka',system-ui,sans-serif;overflow-x:hidden;overscroll-behavior:none;user-select:none;-webkit-user-select:none}}
.app{{min-height:100vh;min-height:100dvh;background:linear-gradient(180deg,#0c0520 0%,#1a0a2e 40%,#0c0520 100%);display:flex;flex-direction:column;max-width:500px;margin:0 auto;position:relative;overflow:hidden}}
.stars{{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:0}}
.star{{position:absolute;background:#FFD700;border-radius:50%;animation:twinkle ease-in-out infinite;opacity:0.3}}
@keyframes twinkle{{0%,100%{{opacity:0.15;transform:scale(1)}}50%{{opacity:0.7;transform:scale(1.8)}}}}
@keyframes float{{0%,100%{{transform:translateY(0) rotate(-5deg)}}50%{{transform:translateY(-10px) rotate(5deg)}}}}
@keyframes glow{{0%,100%{{text-shadow:0 0 10px #FFD700,0 0 20px #FFD70066}}50%{{text-shadow:0 0 20px #FFD700,0 0 40px #FFD700aa,0 0 60px #FFD70055}}}}
@keyframes popIn{{0%{{transform:scale(0.7);opacity:0}}70%{{transform:scale(1.08)}}100%{{transform:scale(1);opacity:1}}}}
@keyframes pulse{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.06)}}}}
.header{{padding:18px 16px 10px;text-align:center;position:relative;z-index:1}}
.header-icons{{font-size:32px;display:flex;justify-content:center;gap:12px}}
.header-icons span{{display:inline-block}}
.header-icons .left{{animation:float 2.5s ease-in-out infinite}}
.header-icons .right{{animation:float 2.5s ease-in-out infinite 0.5s}}
.header h1{{margin:6px 0 2px;font-size:22px;font-family:'Press Start 2P',monospace;color:#FFD700;animation:glow 2s ease-in-out infinite;line-height:1.4}}
.header p{{font-size:13px;color:#c9a0dc;font-family:'Fredoka',sans-serif;font-weight:600;letter-spacing:2px}}
.top-controls{{display:flex;justify-content:center;gap:10px;padding:8px 16px 4px;position:relative;z-index:20}}
.ctrl-btn{{padding:10px 20px;border-radius:28px;color:#fff;font-size:16px;font-family:'Fredoka',sans-serif;font-weight:700;cursor:pointer;letter-spacing:1px;transition:all 0.15s ease;border:2px solid;flex:1;max-width:180px;text-align:center}}
.ctrl-btn:active{{transform:scale(0.93)}}
.mute-btn{{background:linear-gradient(160deg,#ff4444cc,#cc000099);border-color:#ff4444;box-shadow:0 4px 15px rgba(255,0,0,0.3)}}
.mute-btn.muted{{background:linear-gradient(160deg,#666,#444);border-color:#888;box-shadow:0 4px 15px rgba(0,0,0,0.3)}}
.stop-btn{{background:linear-gradient(160deg,#ff8c00cc,#cc660099);border-color:#ff8c00;box-shadow:0 4px 15px rgba(255,140,0,0.3)}}
.tabs{{display:flex;border-bottom:1px solid #ffffff11;background:#0a0a1acc;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);position:sticky;top:0;z-index:10}}
.tab{{flex:1 1 0;display:flex;flex-direction:column;align-items:center;gap:2px;padding:10px 4px 8px;background:transparent;border:none;border-bottom:3px solid transparent;cursor:pointer;transition:all 0.2s ease;color:inherit}}
.tab.active{{border-bottom-style:solid}}
.tab-icon{{font-size:24px;transition:transform 0.2s}}
.tab.active .tab-icon{{transform:scale(1.2)}}
.tab-label{{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px;font-family:'Fredoka',sans-serif;color:#666;transition:color 0.2s}}
.tab.active .tab-label{{color:inherit}}
.grid-container{{flex:1;padding:14px 12px;position:relative;z-index:1}}
.cat-header{{display:flex;align-items:center;gap:8px;margin-bottom:12px;padding:0 4px}}
.cat-header span{{font-size:22px}}
.cat-header h2{{font-size:16px;font-family:'Fredoka',sans-serif;font-weight:700;letter-spacing:1px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}}
.sound-btn{{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:12px 4px 10px;border-radius:16px;cursor:pointer;transition:all 0.12s ease;width:100%;border-width:2px;border-style:solid;animation:popIn 0.3s ease-out both;position:relative;overflow:hidden;touch-action:manipulation}}
.sound-btn::before{{content:'';position:absolute;inset:0;background:radial-gradient(circle at 30% 30%,rgba(255,255,255,0.08),transparent 60%);pointer-events:none}}
.sound-btn .emoji{{font-size:30px;line-height:1;pointer-events:none;filter:drop-shadow(0 2px 4px rgba(0,0,0,0.3))}}
.sound-btn .label{{font-size:10px;font-weight:700;color:#fff;text-transform:uppercase;letter-spacing:0.3px;text-align:center;line-height:1.1;font-family:'Fredoka',sans-serif;pointer-events:none;text-shadow:0 1px 2px rgba(0,0,0,0.5)}}
.start-overlay{{position:fixed;bottom:0;left:0;right:0;padding:16px;text-align:center;background:linear-gradient(180deg,transparent,#0a0a1aee);z-index:20;transition:opacity 0.5s}}
.start-pill{{display:inline-block;padding:10px 24px;background:#FFD70015;border:1px solid #FFD70055;border-radius:24px;color:#FFD700;font-size:12px;font-family:'Fredoka',sans-serif;font-weight:600;animation:pulse 2s ease-in-out infinite;letter-spacing:1px}}
.footer{{padding:10px 16px 24px;text-align:center;position:relative;z-index:1}}
.footer p{{font-size:14px;color:#8866aa;font-family:'Fredoka',sans-serif;font-weight:600}}
</style>
</head>
<body>
<div class="app" id="app">
  <div class="stars" id="stars"></div>
  <div class="header">
    <div class="header-icons"><span class="left">🎭</span><span>📢</span><span class="right">🎭</span></div>
    <h1>BOO HAMAN!</h1>
    <p>PURIM SOUNDBOARD</p>
  </div>
  <div class="top-controls">
    <button class="ctrl-btn mute-btn" id="muteBtn" onclick="toggleMute()">🔇 MUTE</button>
    <button class="ctrl-btn stop-btn" id="stopBtn" onclick="stopAll()">📜 STOP</button>
  </div>
  <div class="tabs" id="tabs"></div>
  <div class="grid-container" id="gridContainer">
    <div class="cat-header" id="catHeader"></div>
    <div class="grid" id="grid"></div>
  </div>
  <div class="start-overlay" id="startOverlay">
    <div class="start-pill">TAP ANY SOUND TO START 🔊</div>
  </div>
  <div class="footer"><p>חג פורים שמח! 🎉</p></div>
</div>

<script>
// ===== EMBEDDED SOUND DATA =====
const S = {js_sounds};

// ===== AUDIO ENGINE =====
const audioCache = {{}};
let audioCtx = null;
let currentAudio = null;
let isMuted = false;

function initAudio() {{
  if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  if (audioCtx.state === 'suspended') audioCtx.resume();
}}

function stopAll() {{
  if (currentAudio) {{
    currentAudio.pause();
    currentAudio.currentTime = 0;
    currentAudio = null;
  }}
  for (const id in audioCache) {{
    if (audioCache[id]) {{
      audioCache[id].pause();
      audioCache[id].currentTime = 0;
    }}
  }}
}}

function toggleMute() {{
  isMuted = !isMuted;
  const btn = document.getElementById('muteBtn');
  if (isMuted) {{
    stopAll();
    btn.textContent = '🔊 UNMUTE';
    btn.classList.add('muted');
  }} else {{
    btn.textContent = '🔇 MUTE';
    btn.classList.remove('muted');
  }}
}}

function playSound(id) {{
  initAudio();
  if (!S[id] || isMuted) return;
  stopAll();
  if (audioCache[id]) {{
    audioCache[id].currentTime = 0;
    audioCache[id].play().catch(()=>{{}});
    currentAudio = audioCache[id];
    return;
  }}
  const audio = new Audio(S[id]);
  audio.volume = 1.0;
  audioCache[id] = audio;
  currentAudio = audio;
  audio.play().catch(()=>{{}});
}}

// ===== APP CONFIG =====
const CATEGORIES = [
  {{ id:'transport', name:'Transport', icon:'🚗', color:'#FF6B35', sounds:[
    {{id:'car_horn',name:'Car Horn',emoji:'🚗'}},
    {{id:'truck_horn',name:'Truck Horn',emoji:'🚛'}},
    {{id:'train_horn',name:'Train Horn',emoji:'🚂'}},
    {{id:'plane',name:'Plane',emoji:'✈️'}},
    {{id:'motor_rev',name:'Motor Rev',emoji:'🏎️'}},
    {{id:'motorbike',name:'Motorbike',emoji:'🏍️'}},
    {{id:'bike_bell',name:'Bike Bell',emoji:'🚲'}},
    {{id:'boat_horn',name:'Foghorn',emoji:'🚢'}},
    {{id:'siren',name:'Siren',emoji:'🚨'}},
    {{id:'helicopter',name:'Helicopter',emoji:'🚁'}},
    {{id:'brakes',name:'Screech!',emoji:'🛞'}},
    {{id:'la_cucaracha',name:'La Cucaracha',emoji:'🎺'}},
  ]}},
  {{ id:'sport', name:'Sport', icon:'🏉', color:'#1B998B', sounds:[
    {{id:'afl_siren',name:'Final Siren',emoji:'📢'}},
    {{id:'crowd_roar',name:'Crowd Roar',emoji:'👥'}},
    {{id:'whistle',name:'Whistle',emoji:'📣'}},
    {{id:'booing',name:'Booooo!',emoji:'👎'}},
    {{id:'leclerc_no',name:'NOOO!',emoji:'🏎️'}},
    {{id:'adelaide',name:'Adelaide',emoji:'🔺'}},
    {{id:'brisbane',name:'Brisbane',emoji:'🦁'}},
    {{id:'bulldogs',name:'Bulldogs',emoji:'🐶'}},
    {{id:'carlton',name:'Carlton',emoji:'💙'}},
    {{id:'collingwood',name:'Collingwood',emoji:'🖤'}},
    {{id:'essendon',name:'Essendon',emoji:'❤️'}},
    {{id:'fremantle',name:'Fremantle',emoji:'⚓'}},
    {{id:'geelong',name:'Geelong',emoji:'🐱'}},
    {{id:'goldcoast',name:'Gold Coast',emoji:'☀️'}},
    {{id:'gws',name:'GWS',emoji:'🧡'}},
    {{id:'hawthorn',name:'Hawthorn',emoji:'🟤'}},
    {{id:'melbourne',name:'Melbourne',emoji:'🔴'}},
    {{id:'north',name:'North Melb',emoji:'💎'}},
    {{id:'port',name:'Port Adel.',emoji:'⚡'}},
    {{id:'richmond',name:'Richmond',emoji:'💛'}},
    {{id:'stkilda',name:'St Kilda',emoji:'🤍'}},
    {{id:'sydney',name:'Sydney',emoji:'🦢'}},
    {{id:'westcoast',name:'West Coast',emoji:'🦅'}},
  ]}},
  {{ id:'animals', name:'Animals', icon:'🐾', color:'#9B59B6', sounds:[
    {{id:'dog_bark',name:'Dog Bark',emoji:'🐶'}},
    {{id:'cat_meow',name:'Cat Meow',emoji:'🐱'}},
    {{id:'cow_moo',name:'Cow Moo',emoji:'🐮'}},
    {{id:'rooster',name:'Rooster',emoji:'🐓'}},
    {{id:'duck_quack',name:'Duck Quack',emoji:'🦆'}},
    {{id:'elephant',name:'Elephant',emoji:'🐘'}},
    {{id:'monkey',name:'Monkey',emoji:'🐒'}},
    {{id:'lion_roar',name:'Lion Roar',emoji:'🦁'}},
    {{id:'horse_gallop',name:'Horse Gallop',emoji:'🐴'}},
    {{id:'snake_hiss',name:'Snake Hiss',emoji:'🐍'}},
    {{id:'frog_ribbit',name:'Frog',emoji:'🐸'}},
    {{id:'crazy_frog',name:'Crazy Frog',emoji:'🐸'}},
    {{id:'pig_oink',name:'Pig Oink',emoji:'🐷'}},
  ]}},
  {{ id:'arcade', name:'Arcade', icon:'🕹️', color:'#E74C3C', sounds:[
    {{id:'coin',name:'Coin!',emoji:'🪙'}},
    {{id:'powerup',name:'Power Up!',emoji:'⭐'}},
    {{id:'oneup',name:'1-UP!',emoji:'🍄'}},
    {{id:'jump',name:'Jump!',emoji:'🦘'}},
    {{id:'warp_pipe',name:'Warp Pipe',emoji:'🟢'}},
    {{id:'laser',name:'Laser!',emoji:'🔫'}},
    {{id:'explosion',name:'Boom!',emoji:'💥'}},
    {{id:'pacman',name:'Waka Waka',emoji:'🟡'}},
    {{id:'pacman_death',name:'Pac Death',emoji:'👻'}},
    {{id:'tetris',name:'Tetris!',emoji:'🧱'}},
    {{id:'ring',name:'Ring!',emoji:'💍'}},
    {{id:'bonus',name:'Bonus!',emoji:'✨'}},
    {{id:'levelup',name:'Level Up!',emoji:'🆙'}},
    {{id:'gameover',name:'Game Over',emoji:'💀'}},
    {{id:'select',name:'Select',emoji:'👆'}},
    {{id:'error_buzz',name:'Error!',emoji:'❌'}},
    {{id:'gragger',name:"Ra'ashan",emoji:'📯'}},
    {{id:'mario_voice',name:"It's-a Me!",emoji:'👨'}},
    {{id:'fight',name:'FIGHT!',emoji:'👊'}},
    {{id:'hadouken',name:'Hadouken!',emoji:'🔥'}},
    {{id:'finish_him',name:'Finish Him!',emoji:'💀'}},
    {{id:'fatality',name:'Fatality!',emoji:'☠️'}},
    {{id:'get_over_here',name:'Get Over Here!',emoji:'🦂'}},
    {{id:'perfect',name:'Perfect!',emoji:'💯'}},
    {{id:'you_win',name:'You Win!',emoji:'🏆'}},
    {{id:'boom_shaka',name:'Boom Shaka!',emoji:'🏀'}},
    {{id:'game_over_man',name:'Game Over Man!',emoji:'👽'}},
    {{id:'body_bag',name:'Body Bag!',emoji:'⚰️'}},
  ]}},
];

let activeCategory = 'transport';
let initialized = false;

// Stars
(function(){{
  const c = document.getElementById('stars');
  for(let i=0;i<35;i++){{
    const s=document.createElement('div'); s.className='star';
    const sz=1.5+Math.random()*3;
    s.style.cssText=`left:${{Math.random()*100}}%;top:${{Math.random()*100}}%;width:${{sz}}px;height:${{sz}}px;animation-duration:${{2+Math.random()*4}}s;animation-delay:${{Math.random()*3}}s;`;
    c.appendChild(s);
  }}
}})();

function renderTabs() {{
  const c=document.getElementById('tabs'); c.innerHTML='';
  CATEGORIES.forEach(cat => {{
    const b=document.createElement('button');
    b.className='tab'+(cat.id===activeCategory?' active':'');
    b.style.color=cat.color;
    if(cat.id===activeCategory){{
      b.style.background=`linear-gradient(180deg,${{cat.color}}33,${{cat.color}}11)`;
      b.style.borderBottomColor=cat.color;
    }}
    b.innerHTML=`<span class="tab-icon">${{cat.icon}}</span><span class="tab-label">${{cat.name}}</span>`;
    b.onclick=()=>{{activeCategory=cat.id;renderTabs();renderGrid()}};
    c.appendChild(b);
  }});
}}

function renderGrid() {{
  const cat=CATEGORIES.find(c=>c.id===activeCategory);
  document.getElementById('catHeader').innerHTML=`<span>${{cat.icon}}</span><h2 style="color:${{cat.color}}">${{cat.name}}</h2>`;
  const grid=document.getElementById('grid'); grid.innerHTML='';
  cat.sounds.forEach((sound,i) => {{
    const btn=document.createElement('button');
    btn.className='sound-btn';
    btn.style.cssText=`background:linear-gradient(160deg,${{cat.color}}30,${{cat.color}}10);border-color:${{cat.color}}55;box-shadow:0 3px 12px rgba(0,0,0,0.4);animation-delay:${{i*0.03}}s;`;
    btn.innerHTML=`<span class="emoji">${{sound.emoji}}</span><span class="label">${{sound.name}}</span>`;

    // Scroll-safe touch handling: only fire sound if finger didn't move
    let touchStartX = 0, touchStartY = 0, isTap = false;

    btn.addEventListener('touchstart', function(e) {{
      touchStartX = e.touches[0].clientX;
      touchStartY = e.touches[0].clientY;
      isTap = true;
      btn.style.transform='scale(0.88)';
      btn.style.background=`${{cat.color}}cc`;
      btn.style.borderColor=cat.color;
      btn.style.boxShadow=`0 0 25px ${{cat.color}}88,inset 0 0 15px ${{cat.color}}44`;
    }}, {{passive:true}});

    btn.addEventListener('touchmove', function(e) {{
      const dx = e.touches[0].clientX - touchStartX;
      const dy = e.touches[0].clientY - touchStartY;
      if (Math.abs(dx) > 8 || Math.abs(dy) > 8) {{
        isTap = false;
        // Reset button visual since user is scrolling
        btn.style.transform='scale(1)';
        btn.style.background=`linear-gradient(160deg,${{cat.color}}30,${{cat.color}}10)`;
        btn.style.borderColor=`${{cat.color}}55`;
        btn.style.boxShadow='0 3px 12px rgba(0,0,0,0.4)';
      }}
    }}, {{passive:true}});

    btn.addEventListener('touchend', function(e) {{
      if (isTap) {{
        e.preventDefault();
        if(!initialized){{initialized=true;const o=document.getElementById('startOverlay');o.style.opacity='0';setTimeout(()=>o.style.display='none',500)}}
        playSound(sound.id);
      }}
      // Reset visual
      setTimeout(()=>{{
        btn.style.transform='scale(1)';
        btn.style.background=`linear-gradient(160deg,${{cat.color}}30,${{cat.color}}10)`;
        btn.style.borderColor=`${{cat.color}}55`;
        btn.style.boxShadow='0 3px 12px rgba(0,0,0,0.4)';
      }}, 120);
    }});

    // Mouse fallback for desktop/emulator
    btn.addEventListener('mousedown', function(e) {{
      btn.style.transform='scale(0.88)';
      btn.style.background=`${{cat.color}}cc`;
      btn.style.borderColor=cat.color;
      btn.style.boxShadow=`0 0 25px ${{cat.color}}88,inset 0 0 15px ${{cat.color}}44`;
    }});
    btn.addEventListener('mouseup', function(e) {{
      if(!initialized){{initialized=true;const o=document.getElementById('startOverlay');o.style.opacity='0';setTimeout(()=>o.style.display='none',500)}}
      playSound(sound.id);
      btn.style.transform='scale(1)';
      btn.style.background=`linear-gradient(160deg,${{cat.color}}30,${{cat.color}}10)`;
      btn.style.borderColor=`${{cat.color}}55`;
      btn.style.boxShadow='0 3px 12px rgba(0,0,0,0.4)';
    }});
    btn.addEventListener('mouseleave', function() {{
      btn.style.transform='scale(1)';
      btn.style.background=`linear-gradient(160deg,${{cat.color}}30,${{cat.color}}10)`;
      btn.style.borderColor=`${{cat.color}}55`;
      btn.style.boxShadow='0 3px 12px rgba(0,0,0,0.4)';
    }});

    grid.appendChild(btn);
  }});
}}

renderTabs();
renderGrid();
</script>
</body>
</html>'''

    return html


def main():
    print("Building base64 sound data...")
    sounds = build_base64_sounds()
    print(f"  {len(sounds)} sounds loaded")

    required = [
        "car_horn", "truck_horn", "train_horn", "plane", "motor_rev", "motorbike",
        "bike_bell", "boat_horn", "siren", "helicopter", "brakes", "la_cucaracha",
        "afl_siren", "crowd_roar", "whistle", "booing", "leclerc_no",
        "adelaide", "brisbane", "bulldogs", "carlton", "collingwood", "essendon",
        "fremantle", "geelong", "goldcoast", "gws", "hawthorn", "melbourne",
        "north", "port", "richmond", "stkilda", "sydney", "westcoast",
        "dog_bark", "cat_meow", "cow_moo", "rooster", "duck_quack", "elephant",
        "monkey", "lion_roar", "horse_gallop", "snake_hiss", "frog_ribbit",
        "crazy_frog", "pig_oink",
        "coin", "powerup", "oneup", "jump", "warp_pipe", "laser", "explosion",
        "pacman", "pacman_death", "fight", "hadouken", "tetris", "levelup",
        "gameover", "ring", "bonus", "select", "error_buzz", "gragger",
        "mario_voice", "boom_shaka", "game_over_man", "body_bag",
        "finish_him", "fatality", "get_over_here", "perfect", "you_win",
    ]
    missing = [s for s in required if s not in sounds]
    if missing:
        print(f"  WARNING: Missing sounds: {', '.join(missing)}")

    print("Building HTML...")
    html = build_html(sounds)

    assets_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "android", "app", "src", "main", "assets", "index.html")
    with open(assets_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  Written to: {assets_path}")
    print(f"  Size: {len(html) // 1024}KB")
    print("Done!")


if __name__ == "__main__":
    main()
