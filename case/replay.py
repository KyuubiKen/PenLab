from refined import *
import json,base64
h=open('page',encoding='utf8').read().replace('Pen motion','Blind replay').replace(' muted ',' ').replace('DATA',json.dumps([None]*60+data[:,:2].round(2).tolist()+[None]*56))
h=h.replace('<section>', '''<p>Low-confidence reading · <strong>AI IS CRAZY + face</strong> &nbsp; / &nbsp; Select a passage to replay it with amplified audio.</p><nav id="passages"></nav><p id="comment"></p><div style="border:1px solid #405369;border-radius:14px;padding:10px"><small>ILLUSTRATED GUESS · TIMED TO SOUND</small><svg viewBox="0 0 620 90" style="display:block;width:100%;max-height:130px" id="ink" aria-label="Proposed lettering and face"></svg></div><section>''')
h=h.replace('<button id=back','<button id=mute>Mute</button><button id=back')
h=h[:h.index('<footer>')]+'''<footer><strong>How to read the trace</strong></footer><p>Blue tracks the rounded end of the pen during likely marker sounds. Gray shows other motion. The orange line on the video follows the angle of the barrel. The strip under the trace marks 27 candidate sound intervals. A single stroke can make several sounds. The green sketch uses hand-authored shapes to illustrate my guess. I treated the big shift at 21.6 seconds as repositioning.</p><details><summary>What is uncertain?</summary><p>The marker tip and page stay hidden. I tested different distances along the barrel and compared movement near the fingers. Changing the assumed length changes the shapes, so the chart shows the visible end in camera coordinates. Letter and drawing labels are guesses. The audio is amplified, with peaks limited.</p></details></main>'''+h[h.index('<script>'):]
h=h.replace('s.max=N-1;', '''const intervals=TIMES,angles=ANGLES;
const paths=[
'M12 73L32 15','M32 15L52 73','M20 51H45','M64 15H100','M82 15V73','M64 73H100',
'M139 15V73','M195 22C168 0 135 34 172 43','M172 43C212 53 181 92 153 66',
'M274 23C225 -16 218 104 275 66','M290 15V73','M290 15Q349 14 319 41L290 43','M307 43L334 73',
'M345 73L366 15','M366 15L387 73','M353 50H379','',
'M400 15H440','M440 15L400 73','M400 73H440','M452 15L473 43L494 15','M473 43V73',
'M549 25V32','M578 25V32','M543 49Q563 80 584 49','M534 43L528 51','M592 43L598 51'];
const lines=paths.map(d=>{if(!d)return null;let q=document.createElementNS('http://www.w3.org/2000/svg','path');q.setAttribute('d',d);q.setAttribute('fill','none');q.setAttribute('stroke','#69f4ca');q.setAttribute('stroke-width',4);q.setAttribute('stroke-linecap','round');q.setAttribute('pathLength',1);q.style.strokeDasharray='1 1';$('ink').append(q);return q});
const sections=[[5.4,'A ?','Two longer sounds and one shorter one could fit two sides and a crossbar.'],[8.5,'I ?','Three short sounds could fit a printed I. The bar directions are unclear.'],[11.9,'I ?','A single short mark. Its identity is uncertain.'],[14.4,'S ?','A reversal could form an S. Reading IS also depends on context.'],[16.6,'C ?','A continuous curved gesture after a large repositioning.'],[18.2,'R ?','A downward motion, a return and a diagonal extension may form an R.'],[20.4,'A ?','Short strokes before a large shift. This is the weakest letter match.'],[23.2,'Z ?','The estimated path goes right, left, then right again.'],[25,'Y ?','A longer turning motion followed by a short mark. A fork and stem are possible.'],[28.2,'Face ?','Two short marks, a longer movement and two more short marks could be facial details.']];
sections.forEach(([t,n])=>{let el=document.createElement('button');el.textContent=t+'s · '+n;el.onclick=()=>{jump(Math.round(t*30));v.play()};$('passages').append(el)});
$('mute').onclick=()=>{v.muted=!v.muted;$('mute').textContent=v.muted?'Unmute':'Mute'};
const likely=k=>intervals.some(([l,r])=>k>=l*30&&k<=r*30);
s.max=N-1;'''.replace('TIMES',json.dumps(times)).replace('ANGLES',json.dumps(hh:=data[:,0].tolist()) if False else json.dumps(gaussian_filter1d(np.load('newaxis.npy'),1,axis=0)[:,2].round(5).tolist())))
h=h.replace("b.strokeStyle='rgba(39,70,210,'+(m.value>1000?.68:1-.8*(j-k)/m.value)+')';","b.strokeStyle=likely(k)?'#2746d2':'#bfc8d4';b.lineWidth=likely(k)?6:2;")
h=h.replace(' let q=points[i];',''' lines.forEach((q,k)=>{if(q){let [l,r]=intervals[k];q.style.strokeDashoffset=1-Math.min(1,Math.max(0,(v.currentTime-l)/(r-l)))}}); 
 let selected=sections.reduce((z,g,k)=>g[0]<=v.currentTime?k:z,-1);
 $('comment').textContent=selected<0?'The first clear marker-like sound begins around 5.7 seconds.':sections[selected][2];
 Array.from($('passages').children).forEach((e,k)=>{e.style.borderColor=k===selected?'#69f4ca':'#344450'});
 b.fillStyle='#dfe5ec';b.fillRect(20,552,680,18);b.fillStyle='#2746d2';for(let [l,r] of intervals)b.fillRect(20+l*30/N*680,552,(r-l)*30/N*680,18);b.fillStyle='#0e202a';b.fillRect(20+i/N*680,544,4,34);
 let q=points[i];if(q){let angle=angles[i-60];a.beginPath();a.moveTo(...q);a.lineTo(q[0]+150*Math.sin(angle),q[1]+150*Math.cos(angle));a.strokeStyle='#ffac42';a.lineWidth=4;a.stroke()}''').replace("q?'Motion trace'","q?(likely(i)?'Likely marker sound':'Pen movement')").replace('jump(60)','jump(159)')
open('Blind-Replay-2.html','w',encoding='utf8').write(h.replace('VIDEO',base64.b64encode(open('soundclip.mp4','rb').read()).decode()))
