// Banners de produto no padrão novo (café + dourado). t = {l1, l2a, l2b, sub, btn}
const ESP='#241812',CREAM='#f3ece1',GOLD='#c9a96a',GOLD2='#e3cc98',MUTED2='#d6c7b3';
const PF='"Playfair Display", serif',MS='Montserrat, sans-serif';
function ctxTools(c){
  const txt=(s,x,y,font,color,ls=0,align='left')=>{c.font=font;c.fillStyle=color;c.textAlign=align;c.letterSpacing=ls+'px';c.fillText(s,x,y);c.letterSpacing='0px';};
  const larg=(s,font)=>{c.font=font;return c.measureText(s).width;};
  const linha2=(t,cx,y,f1,f2,align)=>{const wa=larg(t.l2a,f1),wb=larg(t.l2b,f2);const x0=align==='center'?cx-(wa+wb)/2:cx;txt(t.l2a,x0,y,f1,CREAM);txt(t.l2b,x0+wa,y,f2,GOLD2);};
  const botao=(x,y,w,h,label,size)=>{c.fillStyle=GOLD;c.fillRect(x,y,w,h);txt(label,x+w/2,y+h/2+size*0.37,`600 ${size}px ${MS}`,ESP,size*0.19,'center');};
  return {txt,larg,linha2,botao};
}
function drawWideP(cv,im,S,t,cfg){
  const W=1160,H=456;cv.width=W*S;cv.height=H*S;const c=cv.getContext('2d');c.scale(S,S);c.imageSmoothingQuality='high';
  const {txt,larg,linha2,botao}=ctxTools(c);
  const a=im.amb;c.fillStyle=ESP;c.fillRect(0,0,W,H);
  if(cfg.lado){ // foto à direita, texto à esquerda
    const ah=H*(cfg.zoom||1),aw=a.width*ah/a.height,ax=W-aw+(cfg.dx||0),ay=H-ah+(cfg.dy||0);c.drawImage(a,ax,ay,aw,ah);
    let e=c.createLinearGradient(ax-1,0,ax+300,0);e.addColorStop(0,ESP);e.addColorStop(0.35,'rgba(36,24,18,0.8)');e.addColorStop(1,'rgba(36,24,18,0)');c.fillStyle=e;c.fillRect(ax-1,0,301,H);
    const L=78,lw=150,lh=lw*im.logoGold.height/im.logoGold.width;c.drawImage(im.logoGold,L-4,62,lw,lh);
    const f1=`400 ${cfg.fs}px ${PF}`,f2=`italic 400 ${cfg.fs}px ${PF}`;
    let y=62+lh+cfg.fs*1.25;txt(t.l1,L,y,f1,CREAM);y+=cfg.fs*1.12;linha2(t,L,y,f1,f2,'left');
    txt(t.sub,L,y+34,`400 14px ${MS}`,MUTED2,0.4);botao(L,y+56,cfg.bw||200,42,t.btn,12);return;
  }
  const esc=cfg.esc*W/a.width,aw=a.width*esc,ah=a.height*esc,ax=(W-aw)/2+(cfg.dx||0);cfg.dy=H-ah+(cfg.bot||0);
  c.drawImage(a,ax,cfg.dy,aw,ah);
  const fe=cfg.fade||170;
  let e=c.createLinearGradient(ax-1,0,ax+fe,0);e.addColorStop(0,ESP);e.addColorStop(1,'rgba(36,24,18,0)');c.fillStyle=e;c.fillRect(ax-1,0,fe+1,H);
  e=c.createLinearGradient(ax+aw+1,0,ax+aw-fe,0);e.addColorStop(0,ESP);e.addColorStop(1,'rgba(36,24,18,0)');c.fillStyle=e;c.fillRect(ax+aw-fe,0,fe+1,H);
  if(cfg.dy+ah<H){c.fillStyle=ESP;c.fillRect(0,cfg.dy+ah-1,W,H);}
  const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'rgba(36,24,18,0.92)');g.addColorStop(cfg.g1,'rgba(36,24,18,0.62)');g.addColorStop(cfg.g2,'rgba(36,24,18,0.08)');g.addColorStop(1,'rgba(36,24,18,0)');c.fillStyle=g;c.fillRect(0,0,W,H);
  const v=c.createRadialGradient(W/2,H*0.55,H*0.4,W/2,H*0.55,W*0.62);v.addColorStop(0,'rgba(36,24,18,0)');v.addColorStop(1,'rgba(36,24,18,0.55)');c.fillStyle=v;c.fillRect(0,0,W,H);
  const cx=W/2,lw=118,lh=lw*im.logoGold.height/im.logoGold.width;c.drawImage(im.logoGold,cx-lw/2,cfg.y0,lw,lh);
  const f1=`400 ${cfg.fs}px ${PF}`,f2=`italic 400 ${cfg.fs}px ${PF}`;
  const y1=cfg.y0+lh+cfg.fs*1.05;txt(t.l1,cx,y1,f1,CREAM,0,'center');
  const y2=y1+cfg.fs*1.12;linha2(t,cx,y2,f1,f2,'center');
  txt(t.sub,cx,y2+30,`400 13px ${MS}`,MUTED2,0.4,'center');
  const bw=cfg.bw||186;botao(cx-bw/2,y2+46,bw,38,t.btn,11.5);
}
function drawSquareP(cv,im,S,t,cfg){
  const W=1140,H=1140;cv.width=W*S;cv.height=H*S;const c=cv.getContext('2d');c.scale(S,S);c.imageSmoothingQuality='high';
  const {txt,larg,linha2,botao}=ctxTools(c);
  const a=im.amb;c.fillStyle=ESP;c.fillRect(0,0,W,H);
  const aw=W*(cfg.mz||1.04),ah=a.height*aw/a.width,ax=(W-aw)/2+(cfg.mdx||0),ay=cfg.may!=null?cfg.may:H-ah;
  c.drawImage(a,ax,ay,aw,ah);
  const mf=cfg.mfade||220;let e=c.createLinearGradient(0,ay,0,ay+mf);e.addColorStop(0,ESP);e.addColorStop(1,'rgba(36,24,18,0)');c.fillStyle=e;c.fillRect(0,ay-1,W,mf+1);
  const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'rgba(36,24,18,0.9)');g.addColorStop(cfg.mg1||0.5,'rgba(36,24,18,0.6)');g.addColorStop(cfg.mg2||0.66,'rgba(36,24,18,0.1)');g.addColorStop(1,'rgba(36,24,18,0)');c.fillStyle=g;c.fillRect(0,0,W,H);
  const cx=W/2,lw=260,lh=lw*im.logoGold.height/im.logoGold.width;c.drawImage(im.logoGold,cx-lw/2,70,lw,lh);
  const fs=cfg.mfs||84,f1=`400 ${fs}px ${PF}`,f2=`italic 400 ${fs}px ${PF}`;
  txt(t.l1,cx,70+lh+fs*1.15,f1,CREAM,0,'center');linha2(t,cx,70+lh+fs*2.3,f1,f2,'center');
  const ys=70+lh+fs*2.3;txt(t.sub,cx,ys+64,`500 34px ${MS}`,MUTED2,0.3,'center');
  const bw=cfg.mbw||500;botao(cx-bw/2,ys+104,bw,88,t.btn,27);
}
