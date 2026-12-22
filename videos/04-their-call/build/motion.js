// Fixed print texture. Playback, snapshots and random-access rendering use the same frame.
const grain = document.getElementById("grain").getContext("2d");
const pixels = grain.createImageData(1080,1080);
let seed = 7213;
for(let i=0;i<pixels.data.length;i+=4) {
  seed = (Math.imul(seed,1664525) + 1013904223) >>> 0;
  pixels.data[i] = pixels.data[i+1] = pixels.data[i+2] = seed >>> 24;
  pixels.data[i+3] = 255;
}
grain.putImageData(pixels,0,0);

const tl = gsap.timeline({paused:true});
const show = (target, at) => tl.set(target, {autoAlpha:1}, at);
const hide = (target, at) => tl.set(target, {autoAlpha:0}, at);
function arrive(target, at, props={}, duration=.44, ease="power3.out") {
  tl.from(target,{opacity:0,y:32,duration,ease,...props},at);
}
function swipe(target, at) {
  tl.from(target,{scaleX:0,transformOrigin:"left center",duration:.39,ease:"power3.out"},at);
}
function typing(selector, start, end) {
  arrive(selector,start,{scale:.86,y:14},.18);
  for(let i=0;i<3;i++)
    tl.to(selector+" i:nth-child("+(i+1)+")", {y:-11,duration:.18,repeat:3,yoyo:true,ease:"sine.inOut"}, start+.09*i);
  hide(selector,end);
}
function nod(who,t,r) {
  tl.to("#cafe ."+who+" .head",{rotation:r,transformOrigin:"47% 85%",duration:.41,repeat:1,yoyo:true,ease:"sine.inOut"},t);
}

// 00:00  Two friends at a café. Hold the complete headline from the very first frame.
tl.fromTo("#table",{scale:1.066},{scale:1,duration:4.6,ease:"power1.out"},0);
tl.from("#hook em",{scale:.94,rotation:-2,duration:.52,ease:"back.out(1.3)"},0);
tl.from("#cafe .arm",{rotation:8,transformOrigin:"10% 25%",stagger:.2,duration:.8,ease:"sine.inOut"},0);
tl.to("#cafe .steam",{y:-19,opacity:.15,repeat:3,yoyo:true,duration:1.13,ease:"sine.inOut"},0);
nod("you",.62,6);
nod("friend",2.83,8);
for (const [name,at] of [["you",1.44],["friend",.42],["friend",3.93],["friend",19.42],["you",20.55],["you",22.8]]) {
  tl.to("#cafe ."+name+" .eye",{scaleY:.05,transformOrigin:"center",duration:.07,repeat:1,yoyo:true},at);
}
tl.from("#arc",{opacity:0,duration:.36},.62);
tl.fromTo("#transfer",{x:370,y:717,scale:0,rotation:-22,svgOrigin:"0 0"},
    {scale:1,x:533,y:548,rotation:0,duration:.86,ease:"power2.out"},.66);
tl.to("#transfer",{x:710,y:717,rotation:26,scale:0,duration:.78,ease:"power2.in"},2.21);
tl.to("#arc",{opacity:0,duration:.38},2.72);
tl.to("#hook",{y:-80,opacity:0,duration:.21,ease:"power2.in"},4.4);
hide("#intro",4.6);

// 00:04.6  The line falls, then the sound drops away.
show("#crash",4.6);
arrive("#later",4.6);
tl.fromTo("#crop",{attr:{width:0}},{attr:{width:590},ease:"none",duration:1.48},4.87);
tl.to("#crop",{attr:{width:1080},ease:"power1.in",duration:.64},6.35);
arrive("#fall",6.79,{scale:1.44,y:0},.29,"power3.out");
arrive("#dot",6.93,{scale:.2,y:0,transformOrigin:"50% 50%"},.17);
tl.set("#ring",{opacity:1,scale:.7,transformOrigin:"center"},6.94);
tl.to("#ring",{opacity:0,scale:3,duration:.94,ease:"power1.out"},6.94);
tl.to("#crash",{y:-130,scale:.91,opacity:0,duration:.3,ease:"power2.in"},8.25);
show("#night",8.49);
hide("#crash",8.57);

// 00:08.5  Let the friend's text hang in silence.
arrive("#clock",8.52);
arrive("#incoming .avatar",8.56,{x:-30,y:0});
typing("#incoming .typing",8.65,9.74);
arrive("#incoming .msg",9.74,{scale:.81,y:15,transformOrigin:"0% 100%"},.31,"back.out(1.25)");
tl.to("#incoming",{scale:1.028,duration:3.47,ease:"sine.inOut"},10.13);
arrive("#ready",13.33);
arrive("#ready em",13.81,{y:0});
tl.to("#night",{scale:.78,opacity:.42,duration:.36,ease:"power2.in"},15.76);
show("#rewind",16);
tl.from("#rewind",{xPercent:100,duration:.34,ease:"power3.out"},16);
tl.from("#rewind svg",{x:84,duration:.55,ease:"power3.out"},16.06);
hide("#night",16.35);

// 00:18  Return to the same table. Each new book interrupts the conversation.
show("#intro",18);
hide("#hook",18);
hide("#rewind",18);
arrive("#flashback",18);
nod("you",18.35,-5);
tl.to("#flashback",{opacity:0,y:-42,duration:.19},20.13);
arrive("#lecture",20.3);
tl.from("#table",{scale:1.054,duration:2,ease:"power1.out",immediateRender:false},18);
document.querySelectorAll("#library .book").forEach((book,i) => {
  const t=20.79+i*.285;
  // Shorten the fall as the stack approaches the title, keeping each impact on the beat.
  tl.from(book,{y:-540+i*76,rotation:i%2?-5:4,transformOrigin:"center",duration:.275,ease:"power1.in"},t-.275);
  tl.from(book,{opacity:0,duration:.085},t-.275);
  tl.to(book,{y:-12,rotation:i%2?1:-1,duration:.075,repeat:1,yoyo:true},t);
});
tl.to("#cafe .you .head",{rotation:-7,transformOrigin:"45% 90%",duration:1.3},21.5);
hide("#intro",24);
show("#punch",24);
arrive("#punch .headline",24,{scale:.9,y:0},.25);
arrive("#punch em",24.91,{y:32,scale:1.09},.25);
swipe("#ink",25.13);

// 00:27  Warm daylight and two real anecdotes, then a separate illustrative conversation.
show("#people",26.85);
tl.from("#people",{yPercent:100,duration:.48,ease:"power3.inOut"},26.85);
hide("#punch",27.33);
tl.from("#friends",{y:140,duration:1.1,ease:"power3.out"},26.96);
tl.to("#friends",{scale:1.064,duration:5.9,ease:"none"},28);
arrive("#fifty",27.07);
tl.to("#fifty",{opacity:0,x:-85,duration:.22,ease:"power2.in"},30.35);
arrive("#twenty",30.56,{x:80,y:0});
arrive("#still",31.89);
hide("#people",34);
show("#example",34);
arrive("#example .headline",34,{y:-17});
swipe("#rule",34.23);
for(const [id,t] of [[1,34.54],[2,37.61],[3,39.48],[4,41.37]]) {
  arrive("#msg"+id,t,{scale:.93,transformOrigin:(id%2?"right":"left")+" bottom"},.29,"power3.out");
}
typing("#response",40.42,41.37);
tl.to("#example",{scale:.90,opacity:.45,duration:.33,ease:"power2.in"},43.17);
hide("#example",43.5);

// 00:43.5  Reveal the project. The cover uses the same illustration as the first shot.
show("#mission",43.5);
arrive("#collect",43.51);
tl.to("#collect",{opacity:0,y:-35,duration:.2},46.47);
arrive("#why",46.68);
tl.from("#folio",{rotation:8,y:870,duration:1.05,ease:"power3.out"},43.75);
tl.to("#folio",{rotation:-3,y:-13,duration:4.5,ease:"sine.inOut"},44.87);
hide("#mission",49.65);
show("#call",49.65);
arrive("#brand",49.65,{y:-27});
arrive("#call h1",49.83);
arrive("#call .ask",50.82);
arrive("#handle",51.13);
tl.set("#call",{opacity:1},55);
window.__timelines = window.__timelines || {};
window.__timelines.main = tl;
