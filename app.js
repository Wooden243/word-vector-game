import {createPlot} from './plot.js';
const el=id=>document.getElementById(id);
const plot=createPlot(el('plot')), storage='word-volume-top10-v1';
let board=[],topic='',generation=0,busy=false;
try{board=JSON.parse(localStorage.getItem(storage)||'[]');}catch{}
if(!Array.isArray(board))board=[];
let player='',slide=0;
function show(id){
  for(const page of ['home','players','entry','result'])el(page).hidden=page!==id;
  el('resetBoard').hidden=id!=='home';
  el('ranking').hidden=!['home','result'].includes(id);
}
function render(){
  const body=el('board');
  body.replaceChildren();
  for(const row of board){
    const rank=1+board.filter(other=>other.score>row.score).length;
    const tr=body.insertRow();
    for(const value of [rank,row.player||'名前未登録',...row.words,row.score.toFixed(6)+' / 0.166667'])tr.insertCell().textContent=value;
  }
  if(!board.length){
    const cell=body.insertRow().insertCell();
    cell.colSpan=6;
    cell.textContent='まだスコアがありません。';
  }
}
el('resetBoard').onclick=()=>{
  try{
    localStorage.removeItem(storage);
  }catch{
    el('error').textContent='ランキングをリセットできませんでした。';
    return;
  }
  board=[];render();el('error').textContent='';
};
function choosePlayer(name){
  slide=0;showSlide();show('players');
  el('nickname').value=name;el('nickname').setCustomValidity('');el('nickname').focus();
}
el('nickname').oninput=()=>el('nickname').setCustomValidity('');
const slides=[
  ['二つの言葉で体積を広げよう','お題に対して違う単語を二つ入力します。原点と三語が作る四面体の体積が、そのままスコアになります。','例　お題「音楽」　入力「歴史」「散歩」'],
  ['名詞・動詞・形容詞が使えます','一つの欄に、辞書に登録された一語を入れます。文章や複数語の羅列は一語ずつに分解されません。','使える例　猫 ／ 走る ／ 美しい　　未登録の例　猫が走る'],
  ['活用形は表記ごとに判定','終止形への自動変換はありません。活用形も、その形で登録されていれば使えます。','✓ 走る・走り・美しい　　× 走った・美しかった'],
  ['チェックを確認して判定','緑のチェックは登録済み、赤い×は未登録です。お題と同じ語や、二つの欄に同じ語を入れる組み合わせは使えません。','「判定する」で立体と順位を確認。もう一度遊ぶと、新しいお題に挑戦できます。']
];
function showSlide(){
  const [title,body,example]=slides[slide];
  el('step').textContent='遊び方　'+(slide+1)+' / '+slides.length;
  el('slideTitle').textContent=title;el('slideText').textContent=body;el('sample').textContent=example;
  el('back').disabled=slide===0;
  el('forward').disabled=slide===slides.length-1;
}
el('profile').onsubmit=e=>{
  e.preventDefault();
  player=el('nickname').value.trim();
  if(!player){el('nickname').setCustomValidity('名前を入力してください。');el('nickname').reportValidity();return;}
  start();
};
el('back').onclick=()=>{if(slide>0){slide--;showSlide();}};
el('forward').onclick=()=>{if(slide<slides.length-1){slide++;showSlide();}};
const ids=['b','c'];
async function validate(){
  const version=++generation;
  const words=ids.map(id=>el(id).value.trim().normalize('NFKC'));
  el('judge').disabled=busy;
  ids.forEach(id=>{el(id+'m').textContent=el(id+'n').textContent='';});
  try{
    const flags=await Promise.all(words.map(async word=>{
      if(!word)return false;
      const res=await fetch('/lookup?word='+encodeURIComponent(word));
      if(!res.ok)throw Error();
      return res.json();
    }));
    if(version!==generation)return;

    ids.forEach((id,i)=>{
      const mark=el(id+'m'),note=el(id+'n'), word=words[i];
      if(word){
        mark.textContent=flags[i]?'✓':'×';mark.className=flags[i]?'ok':'bad';
        if(!flags[i])note.textContent='他の単語を選んでください…';
        else if(word===topic||words[0]===words[1])note.textContent='異なる単語を選んでください。';
      }

    });

  }catch{if(version===generation)el('error').textContent='照合できません。もう一度入力してください。';}
}
for(const id of ids){
  for(const event of ['input','compositionend','change'])el(id).addEventListener(event,validate);
}
async function start(){
  try{
    const res=await fetch('/topics');if(!res.ok)throw Error();
    const pool=(await res.json()).filter(w=>w!==topic);
    topic=pool[Math.floor(Math.random()*pool.length)];
    el('topic').textContent=topic;el('play').reset();el('error').textContent='';show('entry');validate();el('b').focus();
  }catch{el('error').textContent='お題を取得できませんでした。';}
}
el('start').onclick=()=>choosePlayer('');
el('again').onclick=()=>choosePlayer(player);
el('cancelStart').onclick=el('toHome').onclick=()=>{show('home');el('error').textContent='';el('start').focus();};
el('play').onsubmit=async e=>{
  e.preventDefault();if(el('judge').disabled||busy)return;
  busy=true;el('judge').disabled=true;el('error').textContent='';
  try{
    const res=await fetch('/judge',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify([topic,...ids.map(id=>el(id).value)])});
    const r=await res.json();if(!res.ok)throw Error(r.error);
    const key=JSON.stringify([player,topic,...r.words.slice(1).sort()]);
    board=board.filter(row=>row.key!==key);
    const rank=1+board.filter(row=>row.score>r.score).length;
    board.push({key,player,words:r.words,score:r.score});
    board.sort((a,b)=>b.score-a.score);board=board.slice(0,10);
    try{localStorage.setItem(storage,JSON.stringify(board));}catch{el('error').textContent='このブラウザで記録を保存できません。';}
    render();el('score').textContent=r.score.toFixed(6);
    el('resultName').textContent=player;
    ['resultTopic','resultB','resultC'].forEach((id,i)=>{el(id).textContent=r.words[i];});
    el('position').textContent=board.some(row=>row.key===key)?rank+' 位':'ランキング圏外';
    show('result');plot.show(r);
  }catch(error){el('error').textContent=error.message;}
  finally{busy=false;if(!el('entry').hidden)validate();}
};
render();
