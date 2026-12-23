<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Head;src:url('FONTS/RobotoSlab-Medium.ttf')}
@font-face{font-family:Head;src:url('FONTS/rudawbold.ttf');unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}
@font-face{font-family:Slab;src:url('FONTS/RobotoSlab-Medium.ttf')}
:root{/*ROOT*/}
*{margin:0;box-sizing:border-box}html{overflow:hidden}body{width:1080px;height:1920px;overflow:hidden;background:var(--bg);position:relative;font-family:Head;direction:ltr}
#st{position:absolute;inset:0;overflow:clip}
.sc{position:absolute;inset:0;overflow:hidden;background:var(--bg);color:var(--tx)}.sc.lt{/*ALT*/}
.ph{position:absolute;overflow:hidden}.ph i{position:absolute;inset:0;background-size:cover;background-repeat:no-repeat;display:block}
.tx{position:absolute;display:flex;flex-direction:column;justify-content:center}
.A{direction:rtl;text-align:right}.B{direction:ltr;text-align:left}
.A .t{font-size:78px;line-height:1.36}.B .t{font-size:70px;line-height:1.2}.t{color:var(--hi);text-wrap:balance}
.b,.li{text-wrap:pretty}.A .b{font-size:53px;line-height:1.56;margin-top:16px}.B .b{font-size:49px;line-height:1.4;margin-top:20px}
.w{display:inline-block}.A .w{margin-left:.27em}.B .w{margin-right:.27em}.hl{color:var(--hi)}.t:has(.hl){color:var(--tx)}.t .hl{color:var(--hi)}bdi{unicode-bidi:isolate;white-space:nowrap}
.li{display:flex;gap:26px;align-items:flex-start;margin-top:22px}.A .li{font-size:50px;line-height:1.46}.B .li{font-size:47px;line-height:1.36}
.li u{flex:none;width:62px;height:62px;border-radius:50%;background:var(--acc);color:var(--on);text-decoration:none;font:36px/62px Slab;text-align:center;margin-top:6px}.li u svg{width:36px;height:36px;margin-top:13px}
.bar{margin-top:20px;font-size:42px}.bar div{display:flex;justify-content:space-between;line-height:1.4}.bar s{display:block;height:36px;border-radius:18px;background:var(--sf);margin-top:6px;overflow:hidden}.bar s i{display:block;height:100%;border-radius:18px;background:var(--acc)}
.p{width:fit-content;max-width:100%;margin-top:26px;background:var(--acc);color:var(--on);border-radius:40px;padding:8px 32px 14px;font-size:41px;line-height:1.5}
.num{font:150px/1.05 Slab;color:var(--acc);direction:ltr}.lt .num{color:var(--hi)}.A .num{text-align:right}.dv{width:220px;height:9px;border-radius:5px;background:var(--acc);margin:30px auto 24px}
.no{position:absolute;width:180px;height:180px;border-radius:50%;background:var(--acc);color:var(--on);border:12px solid var(--bg);font:100px/150px Slab;text-align:center;z-index:5}
/* panel */
.panel .ph{left:0;right:0;top:0;height:935px}.panel .pn{position:absolute;left:0;right:0;top:870px;bottom:0;background:var(--bg);border-radius:56px 56px 0 0;border-top:10px solid var(--acc)}
.panel .tx{left:70px;right:130px;top:915px;height:640px}.panel .no{top:780px}.panel.has .tx{top:975px;height:580px}
/* full */
.full .ph{inset:0}.full .pn{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.28) 0,rgba(0,0,0,0) 24%,rgba(0,0,0,.05) 40%,color-mix(in srgb,var(--bg) 88%,transparent) 62%,var(--bg) 100%)}
.full .tx{left:70px;right:130px;top:900px;height:655px;justify-content:flex-end}.full .no{top:660px}
/* frame */
.frame .ph{left:64px;right:64px;top:345px;height:600px;border-radius:44px;border:12px solid var(--acc);transform:rotate(var(--rot))}.frame .pn{position:absolute;right:-220px;top:-220px;width:900px;height:900px;border-radius:50%;background:var(--sf);opacity:.55}
.frame .tx{left:70px;right:130px;top:1000px;height:555px}.frame .no{top:840px}
/* both dialects */
.duo .tx{left:80px;right:110px;text-align:center}.duo .A,.duo .B{text-align:center}.duo .A .t{font-size:70px}.duo .B .t{font-size:58px}.duo .A .b{font-size:49px;line-height:1.5;margin-top:10px}.duo .B .b{font-size:43px;line-height:1.36;margin-top:12px}
.duo .w{margin:0 .135em!important}.duo .ls{width:fit-content;max-width:100%;margin:0 auto}.duo .A .ls{text-align:right}.duo .B .ls{text-align:left}.duo .sr{direction:ltr}.duo .li{font-size:44px;margin-top:14px}.duo .B .li{font-size:40px}.duo .li u{width:52px;height:52px;font:30px/52px Slab}.duo .li u svg{width:30px;height:30px;margin-top:11px}.duo .p,.cv .p{margin-left:auto;margin-right:auto}.duo .num{text-align:center;font-size:130px}
.duo.panel .ph{height:800px}.duo.panel .pn{top:745px}.duo.panel .tx{top:775px;height:790px}.duo.panel .no{top:655px}.duo.panel.has .tx{top:850px;height:715px}
.duo.full .tx{top:760px;height:800px}.duo.full .no{top:560px}.duo.frame .ph{height:470px;top:340px}.duo.frame .tx{top:845px;height:720px}.duo.frame .no{top:710px}.duo.frame.has .tx{top:900px;height:665px}
/* cover and end */
.cv .A,.cv .B{text-align:center}.cv .tx{left:70px;right:70px}.cv .A .t{font-size:92px;line-height:1.34}.cv .B .t{font-size:84px}.cv .A .b{font-size:60px}.cv .B .b{font-size:54px}.duo.cv .A .t{font-size:82px}.duo.cv .B .t{font-size:68px}
.end .ph{inset:0!important;height:auto!important;border:0!important;transform:none!important;border-radius:0!important}.end .pn{inset:0!important;width:auto!important;height:auto!important;border:0!important;border-radius:0!important;opacity:.9!important;background:var(--bg)!important}
.end .tx{left:90px!important;right:90px!important;top:400px!important;height:1120px!important;text-align:center;align-items:center;justify-content:center!important}.end .A,.end .B{text-align:center}.end .A .t{font-size:82px}.end .B .t{font-size:72px}.end .A .b{font-size:56px}.end .B .b{font-size:50px}
.bl{display:flex;align-items:center;gap:30px;margin-bottom:64px;direction:rtl}.bl svg{width:160px}.bl b{font:90px/1.3 Head;color:var(--btx);display:block}.bl span{font:44px Head;color:var(--bhi);display:block;direction:inherit}
.h{font:54px Slab;color:var(--on);background:var(--acc);border-radius:50px;padding:14px 46px;margin-top:64px;direction:ltr}.sr{font-size:38px;margin-top:40px;opacity:.85}
#bd{position:absolute;top:205px;right:46px;z-index:50;background:color-mix(in srgb,var(--bbg) 95%,transparent);border-radius:22px;padding:12px 24px 16px;display:flex;align-items:center;gap:18px;color:var(--btx);direction:rtl}#bd svg{width:70px}#bd b{font:44px/1.25 Head;display:block;text-align:center}#bd span{font:27px Head;color:var(--bhi);display:block;text-align:center}
#bd.lat,.bl.lat{direction:ltr}
.cr{position:absolute;left:46px;top:222px;font:24px Slab;color:#fff;background:rgba(0,0,0,.55);padding:6px 16px;border-radius:8px;direction:ltr;z-index:6;max-width:560px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#seg{position:absolute;left:70px;right:70px;top:1602px;display:flex;gap:9px;z-index:50}#seg.r{direction:rtl}#seg b{flex:1;height:8px;border-radius:4px;background:rgba(150,150,130,.45);overflow:hidden}#seg i{display:block;height:100%;background:var(--acc)}
</style></head><body><div id="st"></div><div id="bd"></div><div id="seg"></div>
<script>
const C=/*CFG*/,D=C.scenes,rtl=C.lang!='kmr',$=(h)=>{const e=document.createElement('div');e.innerHTML=h;return e};
const OK='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 13l5 5L20 6"/></svg>',NO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"><path d="M5 5l14 14M19 5L5 19"/></svg>';
// words: {Latin group} stays together; *coloured words*; Latin words inside Sorani keep their own direction
const W=(s,r)=>{let hl=false,o=[];String(s).replace(/(\*?)\{([^}]*)\}([^\s]*)|(\S+)/g,(m,st,a,b,c)=>{let w=c,on=hl;
  if(a!=null){w=`<bdi dir="ltr">${a}</bdi>${b.replace(/\*/g,'')}`;if(st)on=hl=true;if(b.includes('*'))hl=false}
  else{if(w.startsWith('*')){on=hl=true;w=w.slice(1)}if(w.includes('*')){hl=false;w=w.replace('*','')}
   if(r){const q=w.match(/^(\(?[A-Za-z@#][^،.؟!:]*(?:\.[A-Za-z0-9][^،.؟!:]*)*\)?)([،.؟!:]*)$/);if(q)w=`<bdi dir="ltr">${q[1]}</bdi>${q[2]}`}}
  o.push(`<span class="w${on?' hl':''}">${w}</span>`)});return o.join('')};
const block=(x,r,d)=>{let h=`<div class="${r?'A':'B'}">`;if(d.num&&(r||C.lang!='duo'))h+=`<div class="num an" data-v="${d.num.v}"></div>`;
 h+=`<div class="t">${W(x.t||'',r)}</div>`;(x.b||[]).forEach(y=>h+=`<div class="b">${W(y,r)}</div>`);
 if(x.l)h+='<div class="ls">';(x.l||[]).forEach((y,j)=>h+=`<div class="li"><u class="an">${d.mark=='ok'?OK:d.mark=='no'?NO:j+1}</u><div>${W(y,r)}</div></div>`);if(x.l)h+='</div>';
 (x.bars||[]).forEach(y=>h+=`<div class="bar an"><div><span>${W(y[0],r)}</span><span>${W(y[1],r)}</span></div><s><i data-w="${y[2]}"></i></s></div>`);
 if(x.p)h+=`<div class="p an">${W(x.p,r)}</div>`;return h+'</div>'};
const lat=/^[A-Za-z]/.test(C.name),badge=`${C.mark}<div><b>${C.name}</b><span>${C.sub}</span></div>`,bd=document.getElementById('bd');bd.innerHTML=badge;if(C.lang=='kmr')bd.className='lat';
const st=document.getElementById('st'),els=[];
D.forEach((d,i)=>{const e=document.createElement('div');e.className=['sc',C.look,d.k||'',C.lang=='duo'?'duo':'',i%2&&!d.k&&C.look!='full'?'lt':'',d.n?'has':''].join(' ');e.style.setProperty('--rot',(i%2?1.6:-1.6)+'deg');
 let h=`<div class="ph"><i style="background-image:url('${d.img}');background-position:${d.pos||'50% 50%'}${d.size?';background-size:'+d.size:''}"></i></div><div class="pn"></div>`;
 if(C.look=='frame'&&d.k!='end')h=`<div class="pn"></div>`+h.replace('<div class="pn"></div>','');
 if(d.credit)h+=`<div class="cr">Photo: ${d.credit}</div>`;
 if(d.n)h+=`<div class="no an" style="${C.lang=='duo'?'left:450px':rtl?'right:70px':'left:70px'}">${d.n}</div>`;
 h+='<div class="tx">';if(d.k=='end')h+=`<div class="bl an${C.lang=='kmr'?' lat':''}">${badge}</div>`;
 h+=block(d,rtl,d);if(C.lang=='duo')h+='<div class="dv an"></div>'+block(d.kmr,false,d);
 if(d.k=='end')h+=`<div class="h an">${C.handle}</div>`+(C.src?`<div class="sr an">${C.source}<bdi dir="ltr">${C.src}</bdi></div>`:'');
 e.innerHTML=h+'</div>';st.append(e);els.push(e)});
const seg=document.getElementById('seg');if(rtl)seg.className='r';D.slice(0,-1).forEach(()=>seg.insertAdjacentHTML('beforeend','<b><i></i></b>'));
const cl=x=>Math.max(0,Math.min(1,x)),out=x=>1-Math.pow(1-cl(x),4),back=x=>{x=cl(x);const c=1.1;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
async function ready(){await Promise.all([document.fonts.load('40px Head','ژ'),document.fonts.load('40px Head','A'),document.fonts.load('40px Slab','A')]);
 await Promise.all(D.map(d=>{const m=new Image();m.src=d.img;return m.decode()}));
 return els.map(e=>{e.style.display='block';const x=e.querySelector('.tx'),H=x.clientHeight;let z=1;const q=[...x.querySelectorAll('.t,.b,.li,.bar,.p,.num')],f=q.map(n=>parseFloat(getComputedStyle(n).fontSize));
  const tall=()=>{const k=[...x.children];return k[k.length-1].getBoundingClientRect().bottom-k[0].getBoundingClientRect().top};
  while((tall()>H||x.scrollWidth>x.clientWidth+1)&&z>.5){z-=.02;q.forEach((n,j)=>n.style.fontSize=f[j]*z+'px')}
  e.querySelectorAll('.num').forEach(n=>n._d=D[els.indexOf(e)].num);e.style.display='none';return z})}
const EN={slide:(e,p)=>e.style.transform=`translateX(${(rtl?-1:1)*(1-p)*1080}px)`,rise:(e,p)=>e.style.transform=`translateY(${(1-p)*1920}px)`,
 zoom:(e,p)=>{e.style.transform=`scale(${1.35-.35*p})`;e.style.opacity=cl(p*1.6)},wipe:(e,p)=>e.style.clipPath=p<1?`circle(${p*1160}px at 50% 45%)`:'none'};
const EX={slide:q=>`translateX(${(rtl?1:-1)*q*300}px)`,rise:q=>`translateY(${-q*400}px)`,zoom:q=>`scale(${1-.12*q})`,wipe:q=>`scale(${1+.06*q})`};
function seek(t){
 els.forEach((e,i)=>{const d=D[i],u=t-d.a,on=u>=-.001&&u<d.d+.8;e.style.display=on?'block':'none';if(!on)return;
  e.style.zIndex=i;e.style.transform='';e.style.opacity=1;e.style.clipPath='none';
  if(i)EN[C.move](e,out(u/.8));if(u>d.d)e.style.transform=EX[C.move](out((u-d.d)/.8));
  const im=e.querySelector('.ph i'),k=cl(u/(d.d+.8)),hook=i?0:.1*Math.pow(1-cl(u/.7),3),z=(i%2?1.16-.12*k:1.03+.13*k)+hook;im.style.transform=`scale(${z}) translate(${(i%2?-1:1)*(k-.5)*24}px,${(k-.5)*-12}px)`;
  // both dialects appear side by side in time, so each reader has the whole scene to read; the cover's words are there from second 0
  e.querySelectorAll('.tx,.no').forEach(tx=>{const run=(root,s0)=>{let n=0;(root.matches('.an')?[root]:root.querySelectorAll('.w,.an')).forEach(w=>{const v=u-s0-n*(i?.075:.05);n+=w.classList.contains('an')&&!w.closest('.li')?3:1;const q=i?cl(v/.35):cl(v/.2+1);
    w.style.transform=`translateY(${(1-back(v/.65))*(i?46:22)}px)`;w.style.opacity=i?q:1;
    const b=w.querySelector('s i');if(b)b.style.width=out((v-.3)/1.4)*100*b.dataset.w+'%';
    if(w._d){const m=w._d,x=out((v-.1)/1.5)*m.v,p=String(m.v).includes('.')?String(m.v).split('.')[1].length:0;w.textContent=(m.pre||'')+x.toLocaleString('en-US',{minimumFractionDigits:p,maximumFractionDigits:p})+(m.suf||'')}})};
   const s=i?.35:-.2;if(tx.matches('.no'))run(tx,s);else{const k=[...tx.children];k.forEach((c,j)=>run(c,s+(d.k=='end'?j*.25:0)))}})});
 [...seg.querySelectorAll('i')].forEach((x,i)=>x.style.width=cl((t-D[i].a)/D[i].d)*100+'%');
 const end=t>=D[D.length-1].a;seg.style.display=end?'none':'flex';bd.style.display=end?'none':'flex'}
</script></body></html>
