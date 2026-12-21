// Camera names and relative source folders are the only scene-specific settings.
const scenes = {
  Vault: {
    name: 'The mausoleum', versions: ['Vault','Original'], other: '../', range: 46,
    panels: ['Funerary urn','Five to midnight','Hourglass','Crescent moon','Marley’s memorial','Stone cross'],
    detail: 'Gallery', side: true
  },
  London: {
    name: 'London square', versions: ['Dusk','Day'], other: 'Day/', range: 250,
    panels: ['The croft','Coach yard','Orchard bend','Mill lane','High street','Market steps'],
    detail: 'Street', separateDepth: true
  },
  Bedchamber: {
    name: 'Scrooge’s bedchamber', versions: ['Evening','Ghost cue'], other: 'Ghost/', range: 34,
    panels: ['Sash window','Door knocker','Linen press','Hearth','Paneled recess','Drawn velvet'],
    detail: 'Drapery', side: true
  }
};
const get = id => document.getElementById(id);
const scene = scenes[document.body.dataset.scene];
const room = scene === scenes.Bedchamber;
const letters = 'ABCDEF';
const views = new Map([['Audience','Audience'], ['Stage center','Stage_center']]);
if (scene.side) views.set('Side seat','Side_seat');
views.set('Inside','Set_inside');
views.set(scene.detail,'Set_'+scene.detail.toLowerCase());
views.set('Overhead','Set_overview');
views.set('All six','Six_projections');
if (room) views.set('Compare curtains','study/first_A');

const projections = ['Full','Masked','Depth'];
const modes = [...scene.versions, 'Compare'];
const slug = label => label.toLowerCase().replaceAll(' ','-');
let panel, mode, view;
function restore() {
  const [cue='default', screen, camera] = location.hash.slice(1).split('/');
  panel = screen && /^[A-F]$/.test(screen) ? screen : 'E';
  mode = modes.find(m => slug(m)===cue) || modes[0];
  view = room && cue==='curtains' ? 'Compare curtains' :
    [...projections,...views.keys()].find(v => slug(v)===camera) || 'Full';
  show();
}
function controls(id, labels, select) {
  for (const name of labels) {
    const b = document.createElement('button');
    b.textContent = name;
    b.onclick = () => {
      select(name);
      show();
      const key = view==='Compare curtains' ? 'curtains' : [slug(mode),panel,slug(view)].join('/');
      history.replaceState(null,'','#'+key);
    };
    get(id).append(b);
  }
}
controls('panels',letters,name=>{
  panel=name;
  if (!projections.includes(view)) view='Full';
});
controls('projections',projections,name=>{view=name});
controls('modes',modes,name=>{
  mode=name;
  if (view==='Compare curtains' || (view==='Depth' && (!scene.separateDepth || name==='Compare'))) view='Full';
  if (room && !hasAlternate()) view='Full';
});
controls('studies',views.keys(),name=>{view=name});
function mark(group,label) {
  for (const button of get(group).querySelectorAll('button')) {
    button.setAttribute('aria-pressed',String(button.textContent===label));
  }
}
function hasAlternate() {
  return !room || ['Full','Masked','Audience','Stage center'].includes(view);
}
function link(text,path) {
  const a=document.createElement('a');
  a.textContent=text;
  a.href=path;
  get('media').append(a);
}
function show() {
  const curtain=view==='Compare curtains', screen=projections.includes(view);
  if (curtain) panel='A';
  if (!hasAlternate() || (view==='Depth' && (!scene.separateDepth || mode==='Compare'))) mode=modes[0];
  const split=mode==='Compare' || curtain;
  const path=(screen ? view.toLowerCase()+'/'+panel : views.get(view))+'.png';
  const original=curtain ? path : scene.other+path;
  const latest=curtain ? 'full/A.png' : path;
  const left=curtain ? 'First pass' : modes[1];
  const right=curtain ? 'Second pass' : modes[0];
  const title=screen ? panel+' · '+scene.panels[letters.indexOf(panel)] :
    curtain ? 'A · Curtain study' : view;
  mark('panels',screen || curtain ? panel : '');
  mark('projections',view);
  mark('studies',view);
  mark('modes',curtain || (view==='Depth' && !scene.separateDepth) ? '' : mode);
  get('title').textContent=title;
  get('image').classList.toggle('split',split);
  const src=split || mode===modes[1] ? original : latest;
  get('base').alt=title+' · '+(split ? left : view==='Depth' ? 'Depth' : mode);
  get('base').src=src;
  get('source').href=src;
  get('source').tabIndex=split ? -1 : 0;
  for (const id of ['shade','marker','compare']) get(id).hidden=!split;
  if (split) {
    get('shade').src=latest;
    get('shade').alt=title+' · '+right;
    get('left').textContent=left;
    get('right').textContent=right;
    get('wipe').setAttribute('aria-label','Width of '+left+' image');
  }
  get('media').replaceChildren();
  if (split) {
    link(left+' image',original);
    link(right+' image',latest);
  } else {
    link('Open image',src);
  }
  if (screen && view!=='Depth') {
    const prefix=scene.separateDepth && mode===modes[1] ? scene.other : '';
    link('Depth map',prefix+'depth/'+panel+'.png');
  }
  if (room) {
    link('Motion viewer','Motion/index.html'+(mode===modes[1] ? '#ghost' : '#firelight'));
    link('Ghost gallery','Ghost/index.html');
  }
  get('notes').textContent=split ? 'Drag the divider or use the slider to compare the two views.' :
    view==='Depth' ? 'Linear depth · Black at the eye, white at '+scene.range+' ft and beyond. Air is excluded.' :
    view==='Masked' ? 'Opaque black follows the provisional screen profile.' :
    view==='Full' ? 'Unmasked projection · 1920 × 581' :
    view==='Audience' ? 'From the seats facing screen E.' :
    view==='Stage center' ? 'Looking up from the center of the stage.' :
    view==='Side seat' ? 'Section D, row D, seat 13.' :
    view==='All six' ? 'Registration sheet · Letters identify the screens.' :
    'Set study with seats and projection equipment hidden.';
}
const figure=get('image');
const wipe=get('wipe');
function setDivider() {figure.style.setProperty('--split',wipe.value+'%')}
wipe.oninput=setDivider;
function drag(e) {
  const box=figure.getBoundingClientRect();
  wipe.value=100*(e.clientX-box.left)/box.width;
  setDivider();
}
figure.onpointerdown=e=>{
  if (get('compare').hidden) return;
  e.preventDefault();
  figure.setPointerCapture(e.pointerId);
  drag(e);
};
figure.onpointermove=e=>{if(figure.hasPointerCapture(e.pointerId)) drag(e)};
get('source').onclick=e=>{if(!get('compare').hidden) e.preventDefault()};
window.addEventListener('hashchange',restore);
restore();
