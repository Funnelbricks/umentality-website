const $=q=>document.querySelector(q), all=q=>[...document.querySelectorAll(q)];
const body=document.body, menu=$('.menu'), bar=$('#topbar'), film=$('#film'), cinema=$('#cinema'), big=$('#cinema video'), seek=$('#seek');
const motion=matchMedia('(prefers-reduced-motion: reduce)');
let paused=motion.matches,onScreen=true;
function navOpen(open){
 body.classList.toggle('open',open);
 menu.setAttribute('aria-expanded',open);
 menu.setAttribute('aria-label',open?'Menu sluiten':'Menu openen');
}
menu.onclick=()=>navOpen(!body.classList.contains('open'));
document.addEventListener('click',e=>{if(!menu.contains(e.target))navOpen(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape' && body.classList.contains('open')){navOpen(false);menu.focus()}});
const links=all('nav a');
function track(){
 bar.classList.toggle('fixed',scrollY>45);
 const active=links.filter(a=>$(a.hash).getBoundingClientRect().top<=innerHeight*.32).pop();
 links.forEach(a=>{a.classList.toggle('current',a===active);if(a===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
}
track();window.addEventListener('scroll',track,{passive:true});
window.addEventListener('resize',()=>{if(innerWidth>1050)navOpen(false);track()});
$('.track').append($('.track>div').cloneNode(true),$('.track>div').cloneNode(true));
function stamp(n){return '00:'+String(Math.floor(n)).padStart(2,'0')}
function update(){
 const t=film.currentTime;
 seek.value=t;seek.style.setProperty('--progress',100*t/18+'%');$('#time').textContent=stamp(t);
 seek.setAttribute('aria-valuetext',stamp(t)+' van 00:18');
 if(!film.paused)requestAnimationFrame(update);
}
function icon(){
 const stopped=film.paused;
 $('#playIcon').setAttribute('d',stopped?'M5 2L16 9 5 16Z':'M4 3H8V15H4ZM11 3H15V15H11Z');
 $('#toggle').setAttribute('aria-label',stopped?'Video afspelen':'Video pauzeren');
 body.classList.toggle('paused',stopped);
}
function sync(){
 if(paused||!onScreen||document.hidden||cinema.open){film.pause();icon();return}
 film.muted=true;
 film.play().catch(icon);
}
film.onplay=()=>{icon();update()};film.onpause=icon;
seek.oninput=()=>{film.currentTime=+seek.value;if(film.paused)update()};
$('#toggle').onclick=()=>{paused=!film.paused;sync()};
const versions=all('[data-film]');
function screenFilm(name){
 const tower=name==='watertoren';
 // 4K op grotere schermen die AV1 aankunnen, anders de gewone versie.
 const scherp=innerWidth>730&&big.canPlayType('video/mp4; codecs="av01.0.12M.10, mp4a.40.2"');
 versions.forEach(button=>button.setAttribute('aria-pressed',String(name===button.dataset.film)));
 big.setAttribute('aria-label',tower?'Twee sporters abseilen van de Watertoren':'De Watertoren, groepstraining op SPORTterras en zwemmen bij sHARINGtheSWIMming in Vlaardingen. Muziek zonder gesproken tekst.');
 big.poster=tower?'toren.webp':'film.webp';
 big.loop=tower;
 const file=name+(scherp?'-4k':'')+'.mp4';
 if(big.getAttribute('src')!==file)big.src=file;
 else big.currentTime=0;
 big.play().catch(()=>{ /* De afspeelknop blijft beschikbaar. */ });
}
versions.forEach(btn=>btn.onclick=()=>screenFilm(btn.dataset.film));
$('#watch').onclick=()=>{
 cinema.showModal();sync();
 screenFilm('umentality-film');
};
cinema.addEventListener('close',()=>{big.pause();sync()});
new IntersectionObserver(es=>{onScreen=es[0].isIntersecting;sync()}).observe($('.stage'));
document.addEventListener('visibilitychange',sync);
motion.onchange=()=>{paused=motion.matches;sync()};
all('dialog').forEach(d=>{
 d.querySelector('.close').onclick=()=>d.close();
 d.onclick=e=>{if(e.target===d&&(!e.target.matches(':hover')||e.clientX<d.getBoundingClientRect().left||e.clientX>d.getBoundingClientRect().right||e.clientY<d.getBoundingClientRect().top||e.clientY>d.getBoundingClientRect().bottom))d.close()};
});
const options=all('#options details');
options.forEach(d=>d.ontoggle=()=>{
 if(!d.open)return;
 options.forEach(x=>{if(x!==d)x.open=false});
 const photo=$('#class-photo');
 photo.src=d.dataset.src+'.webp';photo.alt=d.dataset.alt;
 if(!motion.matches)photo.animate([{opacity:.45},{opacity:1}],{duration:420});
});
const events={
 adem:['31 januari, 7 maart en 4 april 2027','Breathwork Series',[
 ['Drie ochtenden in de Watertoren','Elke sessie duurt van 10.00 tot 12.30 uur. Vanaf 09.45 uur kun je binnenlopen. Je volgt de drie bijeenkomsten als één serie.'],
 ['31 januari · Breath to Focus','Je onderzoekt hoe je met je ademhaling je aandacht bij één taak houdt. Je krijgt uitleg, doet een begeleide oefening en bespreekt hoe je die thuis kunt gebruiken.'],
 ['7 maart · Breath to Perform','Wat verandert er in je ademhaling bij inspanning? Je oefent met verschillende manieren van ademen tijdens een prestatie.'],
 ['4 april · Breath to Recover','Je staat stil bij de overgang van inspanning naar rust. Je kiest een oefening om mee te nemen in je dagelijkse routine.'],
 ['Praktisch','Neem water en een dekentje mee. Controleer in Atleta de actuele prijs en annuleringsvoorwaarden voor de serie van 2027.']
 ],'Inschrijven via Atleta','G0bOnZ4Q10i2'],
 kamp:['2 en 3 oktober 2027','Kamp Flardinga',[
 ['30 uur in Vlaardingen','Je begint zaterdag 2 oktober om 08.00 uur en sluit zondag 3 oktober om 14.00 uur af. De opdrachten blijven geheim tot de start. Soms sta je er alleen voor, op andere momenten kom je alleen verder met de groep.'],
 ['Wie begeleiden je?','Veteranen en militairen begeleiden twee groepen van maximaal 15 deelnemers. Umentality organiseert het kamp met Human Performance Lab en Veteranen Vlaardingen.'],
 ['Selectie en kosten','Vanaf 27 februari kun je je aanmelden voor de selectie. Op 27 maart hoor je of je bent geselecteerd. Je plaats is definitief na betaling. Het jongerentarief is € 150, het volwassenentarief € 250. Jongeren kunnen ook via een sponsorbuddy meedoen.'],
 ['Deelname','De minimumleeftijd is 16 jaar. Tot en met 18 jaar heb je toestemming van je ouders nodig. Je moet blessurevrij zijn, vijf minuten kunnen hardlopen en een push-up kunnen doen. De organisatie stuurt de meldingsinstructies na inschrijving.'],
 ['Leiderschap en sponsoring','Wil je als leidinggevende een voorbereidend programma volgen of een jongere sponsoren? Mail naar info@umentality.nl.']
 ],'Bekijk de selectie bij Atleta','G0bOIA7xyIB7']
};
all('[data-event]').forEach(b=>b.onclick=()=>{
 const id=b.dataset.event, [date,name,info,cta,link]=events[id];
 $('#event img').src=id+'.webp';$('#date').textContent=date;$('#event-title').textContent=name;
 $('.event-copy').replaceChildren();
 for(const [heading,body] of info){
  const h=document.createElement('h3'),p=document.createElement('p');h.textContent=heading;p.textContent=body;
  $('.event-copy').append(h,p);
 }
 $('#event a').textContent=cta;$('#event a').href='https://atleta.cc/e/'+link;
 $('#event').showModal();$('#event').scrollTop=0;
});
all('[data-pane]').forEach(b=>b.onclick=()=>{
 b.parentElement.querySelectorAll('button').forEach(item=>{
  item.setAttribute('aria-pressed',String(item===b));
  document.getElementById(item.dataset.pane).hidden=item!==b
 });
});
all('[data-explain]').forEach((b,i)=>b.onclick=()=>{
 all('[data-explain]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn===b)));
 $('.wheel').style.setProperty('--sector',i*60+'deg');$('#explain').textContent=b.dataset.explain;
});
all('[data-kind-filter]').forEach(b=>b.onclick=()=>{
 all('[data-kind-filter]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn===b)));
 all('.story').forEach(story=>{story.hidden=b.dataset.kindFilter!=='Alles'&&story.dataset.kind!==b.dataset.kindFilter});
});
all('[data-story]').forEach(b=>b.onclick=()=>{
 const reader=$('#story');
 $('.reading').replaceChildren($('#story-'+b.dataset.story).content.cloneNode(true));
 reader.showModal();reader.scrollTop=0;
});
const form=$('form'),fields=form.elements,subject=fields.onderwerp,msg=fields.bericht,user=fields.naam;
let preset='';
function change(){
 const v=subject.value;
 const text=v.startsWith('Proeftraining')?'Ik wil graag een proeftraining '+v.slice(14)+' volgen. Wanneer kan ik meedoen?':v.startsWith('Coaching · ')?'Ik wil graag kennismaken voor '+v.slice(11)+'. Wanneer heb je tijd voor een gesprek?':v.startsWith('Kennis')?'Ik wil graag kennismaken. Wanneer heb je tijd voor een gesprek?':'Ik heb een vraag over ';
 const before=preset;preset='Hoi Wout,\n\n'+text;
 if(!msg.value||msg.value===before)msg.value=preset;
 $('output').textContent='';
}
function openForm(topic){subject.value=topic;change();$('#request').showModal()}
all('[data-topic]').forEach(b=>{
 const topic='Coaching · '+b.dataset.topic;
 subject.add(new Option(topic,topic));
 b.onclick=()=>openForm(topic);
});
subject.onchange=change;
$('#trial').onclick=()=>openForm('Proeftraining '+($('#options details[open] summary')||$('#options summary')).textContent);
all('[data-contact]').forEach(b=>b.onclick=()=>openForm(b.dataset.contact));
function message(){return msg.value.trim()+'\n\nGroet,\n'+user.value.trim()+(fields.telefoon.value.trim()?'\n'+fields.telefoon.value.trim():'')}
const send=form.querySelector('.btn');
form.onsubmit=async e=>{
 e.preventDefault();
 if(send.disabled)return;
 const out=$('output');
 send.disabled=true;send.textContent='Bezig met versturen';out.textContent='';
 try{
  const reply=await fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(form))),signal:AbortSignal.timeout(25000)});
  const result=await reply.json();
  if(!reply.ok||!result.ok)throw Error('send');
  form.reset();preset='';out.textContent='Bedankt, je bericht is verstuurd. We nemen contact met je op.';
 }catch{
  const link=document.createElement('a');
  link.href='mailto:info@umentality.nl?subject='+encodeURIComponent(subject.value)+'&body='+encodeURIComponent(message());
  link.textContent='Open het bericht in je mailapp';
  out.replaceChildren('Versturen is niet gelukt. Je tekst staat er nog. ',link,' of mail naar info@umentality.nl.');
 }finally{send.disabled=false;send.textContent='Verstuur bericht';out.scrollIntoView({block:'end'})}
};
