(() => {
'use strict';
const $ = id => document.getElementById(id);
const {posts, tag, phrase, date} = JSON.parse($('archive').textContent);
const seed = posts.find(p => p.category === 'Instruction');
const matches = p => p.category === 'Exact phrase' || p.category === 'Case variant';
const distinct = rows => new Set(rows.map(p => p.handle.toLowerCase())).size;
const firstDelta = posts[0].delta;
const windowEnd = -firstDelta;
const lastTime = posts[posts.length - 1].delta;
const archiveStart = Date.parse(date + 'T' + seed.time + 'Z'); // Fixed local clock, no machine timezone conversion.
const time = t => new Date(archiveStart + t * 1000).toISOString().slice(11, 19);
const minuteOf = t => Math.floor((t - firstDelta) / 60);
const category = {'Instruction':'Prompt', 'Exact phrase':'Frasa cocok', 'Case variant':'Kapitalisasi berbeda', 'Tag only':'Hanya tagar'};
const state = {full:true, focus:0, timer:null, minute:null};
const chart = $('graphArea');
const shortcuts = {first:firstDelta, seed:0, following:posts.find(p => p.delta > 0).delta};
const afterPrompt = 10 * 60;
const cumulative = t => posts.filter(p => p.delta <= t).length;
const before = cumulative(-1);
const rise = cumulative(afterPrompt) - cumulative(0);
let rows, times, groups, xTime, barStart, markers, axisX, axisY;

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
function relative(t) {
  if (!t) return 'Prompt';
  const a = Math.abs(t), min = Math.floor(a / 60), sec = a % 60;
  return (t > 0 ? '+' : '−') + (min ? min + ' mnt ' : '') + (sec || !min ? sec + ' dtk' : '');
}
function sourceLink(p) {
  const a = el('a', 'source-link', '@' + p.handle);
  a.href = p.url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  a.setAttribute('aria-label', 'Buka unggahan @' + p.handle + ' pukul ' + p.time + ' di X, tab baru');
  const icon = document.createElementNS('http://www.w3.org/2000/svg','svg');
  icon.setAttribute('class','icon');
  icon.setAttribute('aria-hidden','true');
  const use = document.createElementNS(icon.namespaceURI, 'use');
  use.setAttribute('href','#out');
  icon.append(use);
  a.append(icon);
  return a;
}
function words(p) {
  const content = el('p','words');
  // Only exact source spans get emphasis. Never parse a post as HTML.
  const portions = p.text.split(new RegExp('(' + tag + '|\\b' + phrase + '\\b)', 'ig'));
  for (const text of portions) {
    if (text.toLowerCase() === phrase.toLowerCase()) content.append(el('mark','',text));
    else if (text === tag) content.append(el('span','hash',text));
    else content.append(text);
  }
  return content;
}
function timeEl(p) {
  const stamp = el('time', '', p.time);
  stamp.dateTime = date + 'T' + p.time + '+07:00';
  return stamp;
}
function entry(p) {
  const article = el('article','entry');
  article.dataset.id = p.id;
  const line = el('div','byline');
  line.append(el('span','delta',relative(p.delta)),sourceLink(p));
  article.append(line,words(p));
  return article;
}
function preview(batch) {
  const box = $('pickedPosts');
  box.classList.toggle('instruction', batch[0] === seed);
  box.replaceChildren(entry(batch[0]));
  if (batch.length > 1) {
    const more = el('details','others');
    more.append(el('summary','', (batch.length-1) + ' unggahan lainnya'), ...batch.slice(1).map(entry));
    more.ontoggle = () => { if (more.open) stop(); };
    box.append(more);
  }
}

// The archive filter only narrows the source table. It never silently changes the graphic.
function renderTable() {
  const filtered = $('matches').checked;
  const records = filtered ? rows.filter(matches) : rows;
  $('accountCount').textContent = records.length + ' unggahan dari ' + distinct(records) + ' akun';
  $('seed').disabled = filtered;
  $('records').replaceChildren(...records.map(p => {
    const tr = el('tr', p === seed ? 'instruction' : '');
    tr.dataset.delta = p.delta;
    tr.dataset.id = p.id;
    const stamp = el('td'), who = el('td'), text = el('td');
    stamp.append(timeEl(p), el('span','delta',relative(p.delta)));
    who.append(sourceLink(p),el('span','type',category[p.category]));
    text.append(words(p));
    tr.append(stamp,who,text);
    return tr;
  }));
  highlightRows();
}
function highlightRows() {
  if (!$('log').open) return;
  const body = $('records');
  for (const tr of body.rows) {
    const t = +tr.dataset.delta;
    tr.classList.toggle('current',state.minute === null ? t === state.focus : minuteOf(t) === state.minute);
  }
  const first = body.querySelector('.current');
  if (first) $('tableBox').scrollTop = first.offsetTop - body.previousElementSibling.offsetHeight;
}
function range() {
  state.full = $('range').value === 'all';
  rows = state.full ? posts : posts.filter(p => p.delta <= windowEnd);
  groups = new Map();
  for (const p of rows) {
    if (!groups.has(p.delta)) groups.set(p.delta, []);
    groups.get(p.delta).push(p);
  }
  times = [...groups.keys()];
  $('total').textContent = 'Arsip ' + rows.length + ' unggahan';
  const change = state.full ? rise : rows.length - cumulative(0);
  $('explanation').textContent = before + ' unggahan sebelum prompt pukul ' + seed.time + ' WIB. ' + change +
    ' unggahan baru dalam ' + (state.full ? '10 menit' : '92 detik') + ' berikutnya. Total ' + rows.length + ' unggahan termasuk prompt.';
  draw();
  select(groups.has(state.focus) ? state.focus : 0);
  if ($('log').open) renderTable();
}

// The trace and the volume strip share a linear WIB clock, even in the quiet final hour.
function draw() {
  const W = chart.clientWidth, H = chart.clientHeight;
  const narrow = W < 570;
  const left = narrow ? 28 : 36, right = W - (narrow ? 10 : 14);
  const end = state.full ? firstDelta + 60 * (minuteOf(lastTime)+1) : windowEnd;
  const scale = (right-left)/(end-firstDelta);
  const x = t => left + (t-firstDelta)*scale;
  const top = 24, bottom = H-28, floor = bottom - (state.full ? 58 : 86);
  const labelGap = 22;
  const ticks = state.full ? [0,50,100,150] : [0,20,40,60];
  const y = n => floor - (floor-top)*n/ticks.at(-1);
  axisX = x;
  axisY = y;
  xTime = px => (px-left)/scale + firstDelta;
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
  svg.setAttribute('aria-hidden','true');
  const node = (kind, attrs, cls, text) => {
    const o = document.createElementNS(svg.namespaceURI,kind);
    if (cls) o.setAttribute('class',cls);
    for (const [k,v] of Object.entries(attrs)) o.setAttribute(k,v);
    if (text !== undefined) o.textContent = text;
    svg.append(o);
    return o;
  };
  const line = (x1,y1,x2,y2,cls) => node('line',{x1,y1,x2,y2},cls);
  const label = (px,py,text,cls='',anchor='middle') => node('text',{x:px,y:py,'text-anchor':anchor},cls,text);
  const disk = (px,py,r,cls) => node('circle',{cx:px,cy:py,r},cls);
  const diamond = (px,py) => node('path',{d:'M'+px+' '+(py-8)+'l8 8 -8 8 -8 -8Z'},'seed-dot');
  for (const n of ticks) {
    line(left,y(n),right,y(n),n ? 'grid' : 'axis');
    label(left-7,y(n)+4,n,'tick','end');
  }
  let path = 'M' + left + ' ' + floor;
  let count = 0;
  for (const [t,batch] of groups) {
    count += batch.length;
    path += 'H' + x(t) + 'V' + y(count);
  }
  path += 'H' + right;
  node('path',{d:path+'V'+floor+'H'+left+'Z'},'area');
  node('path',{d:path},'count-line');
  line(left,top,left,bottom,'cursor').id = 'cursor';
  disk(x(times.at(-1)),y(count),4.5,'milestone');
  label(right,y(count)-12,count+' unggahan','stamp last','end');

  // Direct labels keep the prompt and the next ten minutes legible even 4 px from the axis.
  const sx = x(0), sy = y(cumulative(0));
  line(sx,sy,sx,bottom,'seed-path');
  diamond(sx,sy);
  if (state.full) {
    const span = Math.max(22, (right-left)*.055);
    const rx = x(afterPrompt), ry = y(cumulative(afterPrompt));
    line(sx+7,sy,sx+span,sy,'seed-leader');
    label(sx+span+6,sy+4,seed.time+' · Prompt muncul','seed-text on-fill','start');
    label(sx+span+6,sy+4+labelGap,before+' unggahan sebelumnya','seed-note on-fill','start');
    line(rx,ry,rx+span,ry,'leader rise');
    disk(rx,ry,5,'milestone rise');
    label(rx+span+6,ry+4,'+'+rise+' unggahan','stamp rise on-fill','start');
    label(rx+span+6,ry+4+labelGap,'dalam 10 menit berikutnya','rise on-fill','start');
  } else {
    label(sx-10,sy-11,'Prompt muncul','seed-text','end');
    label(sx+12,sy+22,'+'+(count-cumulative(0))+' unggahan','stamp last on-fill','start');
    label(sx+12,sy+22+labelGap,'dalam 92 detik','last on-fill','start');
  }
  barStart = floor + 8;
  markers = [];
  line(left,bottom,right,bottom,'axis');
  if (state.full) {
    const bins = new Map();
    for (const p of rows) {
      const m = minuteOf(p.delta);
      if (!bins.has(m)) bins.set(m,[]);
      bins.get(m).push(p);
    }
    const peak = Math.max(...[...bins.values()].map(items => items.length));
    const bw = 60 * scale * .78;
    for (const [minute,items] of bins) {
      const px = x(firstDelta + 60*minute + 30);
      const height = (bottom-barStart)*items.length/peak;
      if (items.length === peak) {
        label(px+bw/2+10,barStart+12,peak+' unggahan/menit','tick peak','start').dataset.minute = minute;
      }
      const bar = node('rect',{x:px-bw/2,y:bottom-height,width:bw,height,'data-minute':minute},'bar');
      const title = document.createElementNS(svg.namespaceURI,'title');
      title.textContent = items[0].time.slice(0,5) + ' · ' + items.length + ' unggahan';
      bar.append(title);
      markers.push({x:px, t:items[0].delta, minute, bar});
    }
  } else {
    // Preserve each second on X. Move only vertically to resolve collisions on narrow screens.
    const step = Math.min(8.6, Math.max(6, scale * 2.35));
    const radius = (step - 1.2)/2;
    const lanes = [];
    for (const p of rows) {
      if (p === seed) continue;
      const px = x(p.delta);
      let i = lanes.findIndex(lastX => px - lastX >= step);
      if (i < 0) i = lanes.length;
      lanes[i] = px;
      const py = bottom-9-i*step;
      const dot = disk(px,py,radius,'dot');
      dot.dataset.delta = p.delta;
      markers.push({t:p.delta,x:px,y:py,dot});
    }
    diamond(sx,bottom-9);
  }
  const dates = state.full ? (narrow ? [0,35,70,105] : [0,15,30,45,60,75,90,105]).map(m=>firstDelta+m*60)
    : (narrow ? [firstDelta,0,windowEnd] : [firstDelta,-46,0,46,windowEnd]);
  for (const t of dates) {
    const anchor = t === firstDelta ? 'start' : t === dates.at(-1) ? 'end' : 'middle';
    line(x(t),bottom,x(t),bottom+5,'axis');
    label(x(t),bottom+21,state.full ? time(t).slice(0,5) : time(t),t===0?'seed-text':'tick',anchor);
  }
  disk(left,floor,5,'pointer').id = 'point';
  chart.replaceChildren(svg);
}
function endOfSelection() {
  return state.minute === null ? state.focus : Math.min(lastTime,firstDelta + 60*(state.minute+1)-1);
}
function showCursor() {
  const t = endOfSelection(), px = axisX(t);
  $('cursor').setAttribute('x1',px);
  $('cursor').setAttribute('x2',px);
  $('cursor').style.display = $('point').style.display = t === 0 ? 'none' : '';
  $('point').setAttribute('cx',px);
  $('point').setAttribute('cy',axisY(cumulative(t)));
  for (const m of markers) {
    if (m.dot) m.dot.classList.toggle('chosen',m.t===state.focus);
    if (m.bar) m.bar.classList.toggle('chosen',m.minute===state.minute);
  }
}
function description() {
  return $('clock').textContent+', '+$('postCount').textContent+'. '+$('pickedPosts').querySelector('.byline').innerText;
}
function select(t, minute=null) {
  state.focus = t;
  state.minute = minute;
  const batch = minute === null ? groups.get(t) : rows.filter(p => minuteOf(p.delta) === minute);
  $('timePrev').disabled = t === times[0];
  $('timeNext').disabled = endOfSelection() >= times.at(-1);
  $('clock').textContent = (minute === null ? time(t) : time(t).slice(0,5)) + ' WIB';
  $('postCount').textContent = cumulative(endOfSelection()) + ' dari ' + rows.length + ' unggahan';
  for (const [id,value] of Object.entries(shortcuts)) $(id).setAttribute('aria-pressed',minute===null && value===t);
  preview(batch);
  showCursor();
  highlightRows();
  chart.setAttribute('aria-valuenow',times.indexOf(t) + 1);
  chart.setAttribute('aria-valuemax',times.length);
  chart.setAttribute('aria-valuetext',description());
  if (!state.timer && document.activeElement !== chart) $('announcer').textContent = description();
}
function stop() {
  clearTimeout(state.timer);
  state.timer = null;
  $('playback').querySelector('use').setAttribute('href','#play');
  $('playback').setAttribute('aria-label','Putar kronologi');
}
function step(n) {
  const base = n>0 && state.minute!==null ? times.findLastIndex(t=>t<=endOfSelection()) : times.indexOf(state.focus);
  const idx = Math.max(0, Math.min(times.length-1,base+n));
  if (idx === times.length-1) stop();
  select(times[idx]);
}
const cadence = 1500;
function play(delay = cadence) {
  if (endOfSelection() >= times.at(-1)) select(times[0]);
  $('playback').querySelector('use').setAttribute('href','#pause');
  $('playback').setAttribute('aria-label','Jeda kronologi');
  function advance() {
    step(1);
    if (state.timer) state.timer = setTimeout(advance, cadence);
  }
  state.timer = setTimeout(advance, delay);
}
$('playback').onclick = () => {
  if (!state.timer) return play();
  stop();
  $('announcer').textContent = description();
};
$('timePrev').onclick = () => { stop(); step(-1); };
$('timeNext').onclick = () => { stop(); step(1); };
for (const [id,t] of Object.entries(shortcuts)) $(id).onclick = () => { stop(); select(t); };
$('range').onchange = () => { stop(); range(); };
$('matches').onchange = () => { stop(); renderTable(); };
$('log').ontoggle = () => {
  stop();
  if ($('log').open) renderTable();
};
chart.onkeydown=e=>{
  const moves = {ArrowLeft:-1,ArrowDown:-1,ArrowRight:1,ArrowUp:1,PageDown:-5,PageUp:5,Home:-times.length,End:times.length};
  if (!(e.key in moves)) return;
  e.preventDefault(); stop(); step(moves[e.key]);
};
chart.onclick = e => {
  stop();
  const box = chart.getBoundingClientRect(), px = e.clientX-box.left, py = e.clientY-box.top;
  if (e.target.matches('.seed-dot, .seed-text, .seed-note, .seed-leader, .seed-path')) { select(0); return; }
  if (e.target.matches('.rise')) { select(times.findLast(t => t <= afterPrompt)); return; }
  if (e.target.matches('.last')) { select(times.at(-1)); return; }
  if (e.target.hasAttribute('data-minute')) {
    const m = markers.find(m => m.minute === +e.target.dataset.minute);
    select(m.t,m.minute);
    return;
  }
  const closest = (list,dist) => list.reduce((best,item) => dist(item)<dist(best) ? item : best);
  if (state.full && py >= barStart && py <= chart.clientHeight-24) {
    const near = closest(markers,m => Math.abs(m.x-px));
    if (Math.abs(near.x-px) <= Math.max(7,axisX(firstDelta+30)-axisX(firstDelta))) select(near.t,near.minute);
    return;
  }
  if (!state.full && py >= barStart) {
    const near = closest(markers,m => Math.hypot(m.x-px,m.y-py));
    if (Math.hypot(near.x-px,near.y-py)<10) { select(near.t); return; }
  }
  select(closest(times,t=>Math.abs(t-xTime(px))));
};
document.addEventListener('visibilitychange',()=>{ if (document.hidden) stop(); });
document.addEventListener('pointerdown', e => {
  if (state.timer && !e.target.closest('#playback')) stop();
});
document.addEventListener('focusin', e => {
  if (state.timer && e.target !== $('playback')) stop();
});
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
reducedMotion.addEventListener('change', () => { if (reducedMotion.matches) stop(); });
range();
if (!document.hidden && !reducedMotion.matches) play(4000);
new ResizeObserver(() => {
  const box = chart.firstChild.viewBox.baseVal;
  if (chart.clientWidth !== box.width || chart.clientHeight !== box.height) {
    draw();
    showCursor();
  }
}).observe(chart);
})();
