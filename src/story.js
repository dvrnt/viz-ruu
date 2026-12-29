(() => {
'use strict';
const $ = id => document.getElementById(id);
const {posts, tag, phrase, date} = JSON.parse($('archive').textContent);
const seed = posts.find(p => p.category === 'Instruction');
const matches = p => p.category === 'Exact phrase' || p.category === 'Case variant';
const distinct = rows => new Set(rows.map(p => p.handle.toLowerCase())).size;
const tagAndPhrase = tag + ' ' + phrase;
const core = posts.filter(matches);
const firstCount = distinct(core.filter(p => p.delta === posts[0].delta));
const firstDelta = posts[0].delta;
const windowEnd = -firstDelta;
const lastTime = posts[posts.length - 1].delta;
const archiveStart = Date.parse(date + 'T' + seed.time + 'Z'); // Fixed local clock, no machine timezone conversion.
const time = t => new Date(archiveStart + t * 1000).toISOString().slice(11, 19);
const minuteOf = t => Math.floor((t - firstDelta) / 60);
const byTime = (a,b) => a.delta - b.delta || a.id.localeCompare(b.id);
const category = {'Instruction':'Instruksi', 'Exact phrase':'Frasa cocok', 'Case variant':'Kapitalisasi berbeda', 'Tag only':'Hanya tagar'};
const earlier = new Map();
for (const p of posts) if (!earlier.has(p.text)) earlier.set(p.text, p);
const counts = new Map();
const unique = new Set();
for (const p of posts) {
  if (matches(p)) unique.add(p.handle.toLowerCase());
  counts.set(p.delta, unique.size);
}
function cumulative(t) {
  const previous = posts.findLast(p => p.delta <= t);
  return previous ? counts.get(previous.delta) : 0;
}
const state = {full:false, focus:0, table:false, limit:4, filtered:false, timer:null, minute:null};
const chart = $('graphArea');
let rows, times, groups, xTime, barStart, markers, graphWidth, axisX, axisY;
function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
function relative(t) {
  if (!t) return 'Instruksi';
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
function noteFor(p) {
  if (p === seed) return 'Saat instruksi ini muncul, ' + cumulative(-1) + ' akun sudah memakai frasa yang disorot.';
  if (p.delta === 7) return 'Unggahan pertama setelah instruksi. Tagar dan frasa muncul berurutan di akhir teks.';
  if (p.handle === 'CantiqDede84584') return 'Seperti unggahan pukul 09:56:39, teks ini juga memuat “sepakat bedah bersama RUU ketenagakerjaan”.';
  if (p.handle === 'wonyoung283161') return 'Dalam delapan detik setelah instruksi, tiga akun sudah memakai tagar dan frasa yang sama sebagai penutup.';
  const previous = earlier.get(p.text);
  if (previous !== p) return 'Seluruh teks sama dengan unggahan @' + previous.handle + ' pukul ' + previous.time + '.';
  if (p.category === 'Tag only') return 'Tagar sama, tetapi tidak ada frasa lengkap yang diminta.';
  return '';
}
function timeEl(p) {
  const stamp = el('time', '', p.time);
  stamp.dateTime = date + 'T' + p.time + '+07:00';
  return stamp;
}
function entry(p) {
  const a = el('article','entry');
  a.dataset.id = p.id;
  const line = el('div','byline');
  const type = p === seed ? 'Instruksi penulisan' : p.text.endsWith(tagAndPhrase) ? 'Tagar dan frasa di akhir' : category[p.category];
  line.append(sourceLink(p), el('span','type',type));
  a.append(line, words(p));
  const note = noteFor(p);
  if (note) a.append(el('p','match-note',note));
  return a;
}
function moment(t) {
  const group = groups.get(t);
  const row = el('div', t === 0 ? 'moment instruction' : 'moment');
  row.dataset.delta = t;
  const when = el('div','when');
  when.append(timeEl(group[0]),el('span','delta', relative(t)));
  if (group.length > 1) when.append(el('span','type',distinct(group) + ' akun'));
  const track = el('div','track');
  track.setAttribute('aria-hidden','true');
  track.append(el('i',!t ? 'symbol seed' : group.some(matches) ? 'symbol' : 'symbol hollow'));
  const entries = el('div','entries');
  entries.append(...group.map(entry));
  row.append(when,track,entries);
  return row;
}
function renderTable() {
  $('records').replaceChildren(...rows.map(p => {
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
}
function showLog() {
  const at = times.indexOf(state.focus);
  if (state.table) {
    const body = $('records');
    for (const tr of body.rows) tr.classList.toggle('current', state.minute === null ? +tr.dataset.delta === state.focus : minuteOf(+tr.dataset.delta)===state.minute);
    const first = body.querySelector('.current');
    if (first) $('tableBox').scrollTop = first.offsetTop - body.previousElementSibling.offsetHeight;
  } else {
    const next = times.slice(at,at+state.limit);
    $('pickedPosts').replaceChildren(...next.map(moment));
    $('more').hidden = next.length + at >= times.length;
  }
}
function range() {
  rows = posts.filter(p => (state.full || p.delta <= windowEnd) && (!state.filtered || matches(p))).sort(byTime);
  groups = new Map();
  for (const p of rows) {
    if (!groups.has(p.delta)) groups.set(p.delta,[]);
    groups.get(p.delta).push(p);
  }
  times = [...groups.keys()];
  if (!groups.has(state.focus)) state.focus = times.find(t => t > state.focus) ?? times.at(-1);
  $('matches').checked = state.filtered;
  $('short').setAttribute('aria-pressed', !state.full);
  $('all').setAttribute('aria-pressed', state.full);
  $('seed').disabled = state.filtered;
  state.minute = null;
  $('tagKey').hidden = !state.full || state.filtered;
  $('keyMark').classList.toggle('block',state.full);
  $('unitKey').textContent = state.full ? 'Unggahan per menit' : '1 titik = 1 unggahan';
  $('explanation').textContent = state.full
    ? 'Dari 09:55:00 sampai 11:40:50 WIB, 135 akun menggunakan frasa ini dalam 137 unggahan.'
    : 'Dalam 92 detik sebelum instruksi, 37 akun memakai frasa ini. Dalam 92 detik setelahnya, 18 akun lain.';
  $('chartHint').textContent = state.full ? 'Pilih batang untuk membaca satu menit.' : 'Pilih titik untuk membaca unggahan.';
  $('total').textContent = rows.length + ' unggahan dari ' + distinct(rows) + ' akun' + (state.filtered ? ' dengan frasa yang sama' : ', termasuk instruksi') + '.';
  if (state.table) renderTable();
  draw();
  select(state.focus);
}

// One linear horizontal scale. The upper trace deduplicates handles, the lower marks count posts.
function draw() {
  const W = chart.clientWidth, H = chart.clientHeight;
  graphWidth = W;
  const narrow = W < 570;
  const left = narrow ? 24 : 36, right = W - (narrow ? 10 : 18);
  const start = firstDelta, end = state.full ? start + 60*(minuteOf(lastTime)+1) : windowEnd;
  const width = right-left, scale = width/(end-start);
  const x = t => left + (t-start)*scale;
  xTime = xx => (xx-left)/scale + start;
  const ceiling = distinct(rows.filter(matches));
  const top = 47, floor = H - 127, bottom = H - 32;
  const y = n => floor - (floor-top)*n/ceiling;
  axisX = x;
  axisY = y;
  const cx = x(0);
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
  const diamond = (px,py,r) => node('path',{d:'M'+px+' '+(py-r)+'l'+r+' '+r+' -'+r+' '+r+' -'+r+' -'+r+'Z'},'seed-dot');
  const ticks = state.full ? [0,45,90,135] : [0,15,30,45,55];
  node('rect',{id:'minuteSelection',x:left,y:floor+1,width:60*scale,height:bottom-floor-1},'minute-selected');
  for (const n of ticks) {
    line(left,y(n),right,y(n),n ? 'grid' : 'axis');
    label(left-6,y(n)+4,n,'tick','end');
  }
  let path = 'M' + left + ' ' + floor;
  let last = 0;
  for (const t of times) {
    const count = cumulative(t);
    if (last !== count) path += 'H' + x(t) + 'V' + y(count);
    last = count;
  }
  path += 'H' + right;
  node('path',{d:path+'V'+floor+'H'+left+'Z'},'area');
  node('path',{d:path},'count-line');
  const endX = x(state.full ? lastTime : windowEnd);
  label(endX, top-11, last + ' akun','stamp','end');
  line(left,bottom,right,bottom,'axis');
  barStart = floor + 8;
  markers = [];
  if (!state.full) {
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
    // Keep the dense 09:55:15 and 09:55:16 stacks clear of annotations.
    label(left,floor+16,firstCount+' akun','ink','middle');
  } else {
    const bins = new Map();
    for (const p of rows) {
      const key = minuteOf(p.delta);
      if (!bins.has(key)) bins.set(key,[]);
      bins.get(key).push(p);
    }
    const height = (bottom-barStart-7)/32;
    const bw = 60*scale*.79;
    for (const [m,items] of bins) {
      const px = x(start+60*m+30);
      let base = bottom;
      for (const [kind,count] of [['bar',items.filter(matches).length],['tag',items.filter(p=>p.category==='Tag only').length],['seed-dot',items.includes(seed)?1:0]]) {
        if (!count) continue;
        const h = count*height;
        const rect = node('rect',{x:px-bw/2,y:base-h,width:bw,height:h},kind);
        rect.dataset.minute = m;
        base -= h;
      }
      markers.push({x:px,t:items[0].delta,n:items.length,minute:m});
    }
    label(left+100*scale+6,barStart+15,markers[0].n+' unggahan','ink','start');
  }
  // The anchor stays at its true second even in minute view or with the instruction filtered out.
  line(cx,32,cx,bottom+4,'seed-path');
  const anchorWidth = narrow ? 118 : 151;
  const tx = Math.max(cx-anchorWidth/2,0);
  node('rect',{x:tx,y:3,width:anchorWidth,height:29,rx:6},'callout');
  label(tx+anchorWidth/2,22,'09:56:32  Instruksi','seed-text');
  if (!state.full) {
    label(cx-10,y(37)-10, '37 akun','stamp','end');
    disk(cx,y(37),4,'seed-dot');
  }
  if (!state.filtered) diamond(cx,bottom,7);
  const dates = state.full ? (narrow ? [start,start+50*60,lastTime] : [start,...[15,30,45,60,75,90].map(m=>start+m*60),lastTime])
    : (narrow ? [start,0,windowEnd] : [start,-46,0,46,windowEnd]);
  for (const t of dates) {
    const a = t === start ? 'start' : t === dates.at(-1) ? 'end' : 'middle';
    const txt = state.full && a === 'middle' ? time(t).slice(0,5) : time(t);
    line(x(t),bottom+1,x(t),bottom+6,'axis');
    label(x(t),bottom+23,txt,t===0?'seed-text':'',a);
  }
  const pointer = line(left,top,left,bottom,'cursor');
  pointer.id = 'cursor';
  const point = disk(left,floor,5,'pointer');
  point.id = 'point';
  chart.replaceChildren(svg);
  showCursor();
}
function showCursor() {
  const px = axisX(endOfSelection());
  const py = axisY(cumulative(endOfSelection()));
  $('minuteSelection').style.display = state.minute !== null ? '' : 'none';
  if (state.minute !== null) $('minuteSelection').setAttribute('x',axisX(firstDelta + state.minute*60));
  const cursor = $('cursor');
  cursor.setAttribute('x1',px);
  cursor.setAttribute('x2',px);
  cursor.style.display = state.focus===0 ? 'none' : '';
  $('point').setAttribute('cx',px);
  $('point').setAttribute('cy',py);
  for (const m of markers) if (m.dot) m.dot.classList.toggle('chosen',m.t===state.focus);
  chart.setAttribute('aria-valuenow',times.indexOf(state.focus) + 1);
  chart.setAttribute('aria-valuemax',times.length);
  chart.setAttribute('aria-valuetext',description());
}
function endOfSelection() {
  return state.minute === null ? state.focus : Math.min(lastTime,firstDelta + 60*(state.minute+1)-1);
}
function description() {
  return $('clock').textContent+', '+cumulative(endOfSelection())+' akun unik telah memakai frasa. '+$('pickedLink').textContent;
}
function select(t, limit=4, minute=null) {
  state.focus = t;
  state.limit = limit;
  state.minute = minute;
  const batch = minute === null ? groups.get(t) : rows.filter(p=>minuteOf(p.delta)===minute);
  $('timePrev').disabled = t === times[0];
  $('timeNext').disabled = endOfSelection() >= times.at(-1);
  $('clock').textContent = (minute===null?time(t):time(t).slice(0,5)) + ' WIB';
  $('accountCount').textContent = cumulative(endOfSelection()) + ' akun sejauh ini';
  $('pickedLink').textContent = minute===null && batch.length===1 ? '@'+batch[0].handle : batch.length+' unggahan';
  $('atMinute').hidden = minute === null;
  $('atMinute').textContent = minute === null ? '' : 'Pukul ' + time(t).slice(0,5) + ' WIB: ' + batch.length + ' unggahan dari ' + distinct(batch) + ' akun.';
  for (const [key,value] of [['first',firstDelta],['seed',0],['following',7]]) $(key).setAttribute('aria-pressed',minute===null && value===t);
  if (!state.timer) $('announcer').textContent = description();
  showCursor();
  showLog();
}
function stop() {
  clearInterval(state.timer);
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
function play() {
  if (state.timer) { stop(); $('announcer').textContent=description(); return; }
  if (endOfSelection() >= times.at(-1)) select(times[0]);
  $('playback').querySelector('use').setAttribute('href','#pause');
  $('playback').setAttribute('aria-label','Jeda kronologi');
  // Event cadence, not simulated wall-clock time. No motion until explicitly started.
  state.timer = setInterval(()=>step(1),1500);
}
$('pickedLink').onclick = stop;
$('playback').onclick = play;
$('timePrev').onclick = () => { stop(); step(-1); };
$('timeNext').onclick = () => { stop(); step(1); };
for (const [key,value] of [['first',firstDelta],['seed',0],['following',7]]) {
  $(key).onclick = () => { stop(); select(value); };
}
for (const id of ['short','all']) $(id).onclick=()=>{
  stop();
  state.full = id === 'all';
  if (!state.full && state.focus > windowEnd) state.focus = state.filtered?7:0;
  range();
};
$('matches').onchange=()=>{ stop(); state.filtered = $('matches').checked; range(); };
$('swap').onclick=()=>{
  stop();
  state.table = !state.table;
  $('tableBox').hidden = !state.table;
  $('inspect').hidden = state.table;
  $('swap').setAttribute('aria-pressed',state.table);
  $('swap').querySelector('span').textContent = state.table?'Kembali ke kronologi':'Baca sebagai tabel';
  if (state.table) renderTable();
  else if (state.minute !== null) {
    state.limit = times.filter(t => minuteOf(t) === state.minute).length;
    $('atMinute').textContent = 'Pukul ' + time(state.focus).slice(0,5) + ' WIB: ' + rows.filter(p=>minuteOf(p.delta)===state.minute).length + ' unggahan.';
  }
  showLog();
};
$('more').onclick=()=>{
  stop();
  const start = times.indexOf(state.focus) + state.limit;
  const next = times.slice(start,start+5);
  $('pickedPosts').append(...next.map(moment));
  state.limit += next.length;
  if (state.minute !== null) $('atMinute').textContent = 'Mulai pukul ' + time(state.focus).slice(0,5) + ' WIB.';
  $('more').hidden = start + next.length >= times.length;
  const firstNew = $('pickedPosts').querySelector('[data-delta="' + next[0] + '"] .source-link');
  if (firstNew) firstNew.focus({preventScroll:true});
};
chart.onkeydown=e=>{
  const moves = {ArrowLeft:-1,ArrowDown:-1,ArrowRight:1,ArrowUp:1,PageDown:-5,PageUp:5,Home:-times.length,End:times.length};
  if (!(e.key in moves)) return;
  e.preventDefault(); stop(); step(moves[e.key]);
};
chart.onclick=e=>{
  stop();
  const box = chart.getBoundingClientRect(), px=e.clientX-box.left, py=e.clientY-box.top;
  if (!state.filtered && (e.target.classList.contains('seed-dot') || e.target.classList.contains('callout') || e.target.classList.contains('seed-text'))) {select(0);return;}
  const closest = (list,dist) => list.reduce((best,item)=>dist(item)<dist(best)?item:best);
  if (state.full && py >= barStart && py <= chart.clientHeight-26) {
    const minute = closest(markers,m=>Math.abs(m.x-px));
    const count = times.filter(t => minuteOf(t) === minute.minute).length;
    if (Math.abs(minute.x-px) > Math.max(7,axisX(firstDelta+30)-axisX(firstDelta))) return;
    select(minute.t,count,minute.minute);
  } else if (e.target.classList.contains('dot')) {
    select(+e.target.dataset.delta);
  } else if (!state.full && py>=barStart && markers.length) {
    const near = closest(markers,m=>Math.hypot(m.x-px,m.y-py));
    if (Math.hypot(near.x-px,near.y-py)<10) { select(near.t); return; }
    select(closest(times,t=>Math.abs(t-xTime(px))));
  } else select(closest(times,t=>Math.abs(t-xTime(px))));
};
document.addEventListener('visibilitychange',()=>{ if(document.hidden) stop(); });
range();
new ResizeObserver(()=>{ if(chart.clientWidth!==graphWidth || chart.clientHeight!==chart.firstChild.viewBox.baseVal.height) draw(); }).observe(chart);
})();
