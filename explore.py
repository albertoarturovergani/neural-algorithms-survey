"""Build the offline Italian graph explorer from the two benchmark CSVs.

Run with Python 3.10+ from the directory above benchmark or pass a different
benchmark directory as the sole argument. No external runtime assets.
"""
from pathlib import Path
import csv
import json
import math
import sys

ROOT = Path(__file__).resolve().parent
DATA = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'benchmark'


def load_data():
    with (DATA/'graph_edges.csv').open(encoding='utf-8-sig',newline='') as f:
        edges=list(csv.DictReader(f))
    with (DATA/'graph_metrics.csv').open(encoding='utf-8-sig',newline='') as f:
        stats=list(csv.DictReader(f))
    labels=list(dict.fromkeys(r['target'] for r in edges))
    n=len(labels)
    lookup={(r['target'],r['source']):r for r in edges}
    assert len(lookup)==len(edges)==n*(n-1)==5700
    pairs=[lookup[t,s] for t in labels for s in labels if t!=s]
    weights=[float(r['true_weight']) for r in pairs]
    out={'names':labels,'w':weights,'metrics':{}}
    for st in stats:
        key=st['model']+'_'+st['h_ms']
        record={k:float(v) if v else None for k,v in st.items() if k!='model'}
        beta=[float(r[key+'ms_coefficient']) for r in pairs]
        selected=''.join(r[key+'ms_selected'] for r in pairs)
        assert all(math.isfinite(b) for b in beta)
        assert all(c in '01' for c in selected)
        mag=sorted(map(abs,beta))
        q=int(record['quantile'])
        if q==100:
            cut=None
        else:
            k=(len(mag)-1)*q/100.
            j=int(k)
            cut=mag[j]+(k-j)*(mag[j+1]-mag[j])
        for c,b in zip(selected,beta):
            assert (c=='1')==(cut is not None and abs(b)>=cut and b!=0)
        tp=sum(w>0 and c=='1' for w,c in zip(weights,selected))
        assert tp==record['tp'] and selected.count('1')==record['edges']
        assert sum(w>0 for w in weights)-tp==record['fn']
        assert record['fp']==record['edges']-tp
        out['metrics'][key]={**record,'beta':beta,'selected':selected,'cut':cut}
    assert len(out['metrics'])==16
    return json.dumps(out,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')


HTML="""<!doctype html>
<html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wilson–Cowan · Esplora il grafo</title>
<style>
:root{--ink:#153347;--muted:#476171;--hair:#d3dfe2;--paper:#fff;--sea:#006862;
--tp:#00736c;--fp:#b74a1d;--fn:#6c4da0;--tn:#5e7280;--shade:#f0f5f5}
*{box-sizing:border-box}
body{margin:0;background:#f4f7f7;color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;font-variant-numeric:tabular-nums}
main{width:min(1210px,96%);margin:0 auto;padding:23px 10px 38px}
p,h1,h2,h3{margin:0}h1{font-size:clamp(25px,3vw,36px);line-height:1.2;letter-spacing:-.03em;margin:8px 0}
h2{font-size:19px;line-height:1.2;letter-spacing:-.015em}h3{font-size:15px}
p{color:var(--muted)}button,select{font:inherit;color:inherit;background:white;cursor:pointer}
button:focus-visible,select:focus-visible,[tabindex]:focus-visible{outline:3px solid #d88a21;outline-offset:2px}
button{border:1px solid var(--hair);border-radius:6px;padding:8px 12px}
button:hover,select:hover{border-color:var(--sea)}
button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
.over{display:flex;align-items:center;justify-content:space-between;font-size:12px;letter-spacing:.11em;font-weight:700;color:var(--sea);gap:10px;flex-wrap:wrap}
.over span:last-child{color:var(--muted);font-weight:500;letter-spacing:.03em}
header{margin-bottom:20px}
.controls{display:grid;grid-template-columns:1fr 1.15fr 1.2fr;gap:18px}
label,fieldset legend{font-size:13px;font-weight:650;display:block;margin-bottom:6px;padding:0}
select{display:block;width:100%;height:41px;border-radius:6px;border:1px solid #aebfc6;padding:0 10px}
fieldset{border:0;margin:0;padding:0;min-width:0}#hours{display:flex;gap:4px}#hours button{flex:1;padding:0 4px;white-space:nowrap;height:41px;font-size:14px}
.box{background:var(--paper);border:1px solid var(--hair);border-radius:12px;padding:20px 22px}
#method{font-size:14px;margin:12px 0 0;padding-top:10px;border-top:1px solid var(--hair)}
.flex{display:flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:space-between}
.heading{margin:24px 0 11px}#summary{font-size:14px}
#filters{display:flex;gap:6px;flex-wrap:wrap;border-bottom:1px solid var(--hair);padding-bottom:14px}
#filters button{display:flex;align-items:center;gap:8px;font-size:13px;padding:7px 10px}
#filters b{font-size:14px}
.tp{--status:var(--tp)}.fp{--status:var(--fp)}.fn{--status:var(--fn)}.tn{--status:var(--tn)}
#filters button:not([aria-pressed=true]){color:var(--status,var(--ink))}
#filters i{font-style:normal;font-size:15px}
.bodygrid{display:grid;grid-template-columns:minmax(0,1.19fr) minmax(0,1fr);gap:21px;margin-top:12px}
#chart{display:flex;align-items:center;justify-content:center;min-height:290px}
#chart svg{width:100%;display:block;max-height:468px;overflow:visible}
#chart .arm{cursor:pointer;transition:opacity .1s}
#chart .arm .label{font-weight:600;fill:var(--status)}
#chart .dim{opacity:.23}
#chart .chosen .bg{fill:#e9f2f3}
#chart .chosen .label{font-weight:800}
#chart .chosen .wire{stroke-width:2.6px}
#chart .empty{color:var(--muted);text-align:center;max-width:320px}
.side{padding-left:18px;border-left:1px solid var(--hair)}
.scroll{height:365px;overflow:auto;scrollbar-color:#b9c9cc #fff;scrollbar-width:thin}
table{width:100%;border-spacing:0;font-size:13px;text-align:right}
td,th{padding:7px 6px;border-bottom:1px solid #e8eded;white-space:nowrap}
th{font-size:12px;color:#49626f;font-weight:600}
th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){text-align:left}
.scroll th{position:sticky;top:0;background:var(--shade);z-index:2}
tbody tr[data-source]{cursor:pointer}
tbody tr[data-source]:hover,tbody tr.active{background:#e8f4f2}
td:last-child .code{font-weight:750;color:var(--status)}
.src{background:none;border:0;padding:0px;font-weight:650;text-align:left}
#edge{padding:12px 13px;background:var(--shade);border-radius:6px;margin-top:10px;color:var(--ink);font-size:13px;min-height:68px}
#edge strong{color:var(--status)}
#localnote,.small{font-size:13px;color:var(--muted)}
#localnote{border-top:1px solid var(--hair);padding-top:12px;margin-top:12px}
#threshold{color:var(--ink);font-size:14px;margin-bottom:16px}
.grid2{display:grid;grid-template-columns:1.05fr 1fr;gap:26px;align-items:center}
#matrix th:first-child{text-align:left}#matrix td{text-align:center;border:0;padding:3px}
#matrix th{border:0;padding:3px;font-size:13px;text-align:center}
#matrix button{font-weight:600;width:100%;font-size:13px;padding:8px 4px;border:1px solid transparent}
#matrix button:hover{border-color:var(--sea)}
#matrix button[aria-pressed=true]{outline:2px solid var(--ink);outline-offset:0}
#metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
#metrics span{color:var(--muted);display:block;font-size:12px}
#metrics b{font-size:22px;font-weight:680;line-height:1.5}
.foot{border-top:1px solid var(--hair);margin-top:16px;padding-top:13px}
details{margin-top:20px;color:var(--muted);font-size:14px}
summary{font-weight:650;cursor:pointer;color:var(--ink)}
details p{margin:9px 0}footer{margin-top:24px;color:var(--muted);font-size:12px}
@media(max-width:940px){.bodygrid{grid-template-columns:1fr 1fr;gap:12px}.side{padding-left:10px}.controls{gap:9px}#chart svg{max-height:410px}.box{padding:16px}.scroll{height:314px}}
@media(max-width:810px){.bodygrid,.grid2{grid-template-columns:1fr}.side{border:0;border-top:1px solid var(--hair);padding:12px 0 0}.controls{grid-template-columns:1fr 1fr}.controls fieldset{grid-column:span 2}#chart svg{max-height:456px}.heading{margin-top:19px}.box{padding:13px}#filters button{padding:6px}#metrics{gap:7px}main{padding:16px 3px 28px}.over span:last-child{font-size:11px}}
@media(max-width:500px){.controls{grid-template-columns:1fr}.controls fieldset{grid-column:auto}.scroll td,.scroll th{padding:7px 4px;font-size:12px}#metrics b{font-size:17px}#matrix th,#matrix button{font-size:11px;padding:7px 2px}#matrix td{padding:2px}#chart{min-height:190px}#matrix th:first-child{white-space:normal}}
@media print{body{background:white}main{width:100%;padding:0}.box{break-inside:avoid}.scroll{height:304px}#chart svg{max-height:360px}.bodygrid,.grid2{grid-template-columns:1fr 1fr}.heading{break-after:avoid}}
</style></head>
<body><main>
<header>
<div class="over"><span>THE VIRTUAL BRAIN &nbsp; / &nbsp; WILSON–COWAN</span><span>76 regioni &nbsp; · &nbsp; 5.700 coppie dirette &nbsp; · &nbsp; Dati simulati</span></div>
<h1>Quali connessioni ritrova il modello?</h1>
<p>Il connettoma del simulatore era nascosto durante la stima. Confronta gli ingressi stimati con i collegamenti diretti presenti in TVB.</p>
</header>
<section class="box" aria-label="Controlli">
<div class="controls">
<div><label for="target">Regione bersaglio</label><select id="target"></select></div>
<div><label for="model">Modello</label><select id="model"></select></div>
<fieldset><legend>Intervallo di osservazione <i>h</i></legend><div id="hours"></div></fieldset>
</div>
<p id="method"></p>
</section>
<div class="flex heading"><h2 id="region">Ingressi</h2><p id="summary" aria-live="polite"></p></div>
<section class="box" aria-labelledby="region">
<div id="filters" role="group" aria-label="Filtra gli esiti nella regione"></div>
<div class="bodygrid">
<div id="chart"></div>
<div class="side"><div class="scroll" id="scroll"><table aria-label="Graduatoria regionale per valore assoluto del coefficiente"><thead><tr><th>Rango</th><th>Sorgente</th><th title="Coefficiente stimato prima della soglia">Stima β</th><th title="Peso nel connettoma TVB">Peso TVB</th><th>Esito</th></tr></thead><tbody id="rows"></tbody></table></div>
<div id="edge" aria-live="polite"></div></div>
</div>
<p id="localnote"></p>
</section>
<div class="flex heading"><h2>Intera rete</h2><p class="small">Tutte le sorgenti e i bersagli, escluse le autoconnessioni</p></div>
<section class="box" aria-label="Prestazioni globali">
<p id="threshold"></p>
<div class="grid2"><div><h3>Precisione media (AP)</h3><table id="matrix" aria-label="Seleziona modello e intervallo dalla matrice di precisione media"></table>
<p class="small">Seleziona una cella per cambiare modello e intervallo.</p></div>
<div id="metrics"></div></div>
<p class="small foot">L’AP valuta l’intera graduatoria prima della soglia. Il riferimento dato dalla frazione di connessioni presenti è <b id="prev"></b>. La soglia è scelta per prevedere l’attività e può escludere tutti i collegamenti interregionali anche con un’AP superiore a questo valore.</p>
</section>
<details><summary>Come leggere i risultati e come è stata scelta la soglia</summary>
<p><b>Dati.</b> Una traiettoria senza stimolo per ciascuna configurazione iniziale, con inibizione bassa nella regione designata. Si usano 192 configurazioni per la stima, 48 per la validazione e 384 per misurare l’errore di previsione. Il confronto con il grafo riguarda un unico connettoma.</p>
<p><b>Intervallo h.</b> Il modello osserva lo stato iniziale e impara la variazione su 1, 5, 10 o 20 ms. Il passo interno di TVB resta 0,1 ms. Più passaggi intermedi possono contribuire alla stessa dipendenza osservata.</p>
<p><b>Direzione.</b> La freccia va dalla sorgente al bersaglio. Un peso TVB positivo indica una connessione diretta nel simulatore. β è il coefficiente dell’eccitazione iniziale della sorgente nella regressione per il bersaglio. È espresso nella scala del modello. Segno e grandezza non sono pesi sinaptici. Una dipendenza stimata può riflettere percorsi indiretti o variabili nascoste.</p>
<p><b>Soglia.</b> Si ordinano i 5.700 valori di |β| sull’intera rete. Per ciascun modello e intervallo si confrontano i percentili da 0 a 99 e un’opzione che elimina tutte le connessioni tra regioni. Si sceglie la prima soglia che minimizza l’errore quadratico medio dell’eccitazione prevista in validazione. Le variabili locali rimangono nel modello. Il grafo vero interviene solo nella valutazione.</p>
<p><b>Metriche.</b> La precisione è la frazione di archi corretti fra quelli selezionati. La sensibilità è la frazione di archi TVB ritrovati. F1 ne sintetizza la media armonica. Il trattino indica un denominatore nullo. L’RMSE misura lo scarto quadratico medio alla fine dell’intervallo, in unità di attività del modello. I ranghi nella tabella sono locali alla regione scelta e precedono la soglia.</p>
<p><b>Sigle.</b> Il prefisso r indica l’emisfero destro e l quello sinistro. Le etichette sono quelle del file di connettività TVB a 76 regioni.</p>
</details>
<footer>Dati locali &nbsp;·&nbsp; graph_edges.csv e graph_metrics.csv &nbsp;·&nbsp; La pagina funziona senza connessione.</footer>
</main>
<script type="application/json" id="dataset">__PAYLOAD__</script>
<script>
'use strict';
const data=JSON.parse(document.getElementById('dataset').textContent);
const names=data.names, N=names.length;
const $=id=>document.getElementById(id);
const modes={
 affine:['Affine','Una regola affine usa l’eccitazione di tutte le regioni e l’inibizione locale.'],
 cubic:['Cubico locale','La regola cubica aggiunge prodotti e potenze fino al terzo grado di eccitazione e inibizione locali. Le altre regioni entrano linearmente.'],
 link:['Inversa con I','Il modello usa l’inversa della sigmoide e alcune proprietà note della dinamica locale di Wilson–Cowan. Osserva anche l’inibizione locale I.'],
 noI:['Inversa senza I','Il modello usa la stessa trasformazione inversa della dinamica locale, ma non osserva l’inibizione I.']
};
const labels={all:'Tutte le coppie',tp:'Ritrovate',fp:'Aggiunte',fn:'Mancate',tn:'Assenti in entrambi'};
const symbols={tp:'●',fp:'▲',fn:'◆',tn:'○',all:''};
const codes={tp:'VP',fp:'FP',fn:'FN',tn:'VN'};
const texts={tp:'Connessione TVB ritrovata',fp:'Falso positivo',fn:'Connessione TVB mancata',tn:'Assente in entrambi'};
const colors={tp:'#00736c',fp:'#b74a1d',fn:'#6c4da0',tn:'#5e7280'};
const times=[1,5,10,20];
let h=1, category='all', picked=null, list=[], view=[];
const number=(n,k=3)=>n===null?'—':n.toLocaleString('it-IT',{minimumFractionDigits:k,maximumFractionDigits:k});
const pct=x=>x===null?'—':number(100*x,1)+'%';
const beta=x=>Math.abs(x)>0&&Math.abs(x)<.00001?x.toExponential(2).replace('.',','):number(x,5);
const fmt=x=>Number(x).toLocaleString('it-IT');
const key=()=> $('model').value+'_'+h;
function option(id,v,t){const o=document.createElement('option');o.value=v;o.textContent=t;$(id).appendChild(o)}
for(const name of names)option('target',name,name+'  ·  '+(name[0]==='r'?'destra':'sinistra'));
for(const k in modes)option('model',k,modes[k][0]);
$('target').value='rM1';$('model').value='link';
$('target').onchange=$('model').onchange=()=>{category='all';render()};
function choose(k,t){$('model').value=k;h=t;category='all';render()}
function highlight(source,show=true){
  const item=view.find(x=>x.s===source);if(!item)return;
  picked=source;
  document.querySelectorAll('.arm').forEach(el=>{
    el.classList.toggle('chosen',el.dataset.source===source);
    el.classList.toggle('dim',el.dataset.source!==source&&item.type!=='tn');
  });
  document.querySelectorAll('#rows tr[data-source]').forEach(el=>{
    const yes=el.dataset.source===source;el.classList.toggle('active',yes);
    if(yes&&show){
      const sc=$('scroll'),dy=el.getBoundingClientRect().top-sc.getBoundingClientRect().top;
      if(dy<33||dy+el.offsetHeight>sc.clientHeight)sc.scrollTop+=dy-sc.clientHeight/2;
    }
  });
  $('edge').className=item.type;
  $('edge').innerHTML='<strong>'+item.s+' → '+$('target').value+' &nbsp;·&nbsp; '+texts[item.type]+'</strong><br>Rango '+item.rank+' su 75 &nbsp;·&nbsp; β '+beta(item.b)+' &nbsp;·&nbsp; Peso TVB '+beta(item.w);
}
function diagram(target){
 const edges=view.filter(d=>d.type!=='tn');
 if(!edges.length){
   const msg=category==='tn'?'Queste coppie non hanno collegamenti diretti nel simulatore né archi selezionati.':'Nessun collegamento per questo filtro.';
   $('chart').innerHTML='<div class="empty"><h2>'+target+'</h2><p>'+msg+'</p></div>';return;
 }
 const split=Math.ceil(edges.length/2), height=Math.min(480,Math.max(390,split*21+12)), cy=height/2;
 let svg='<svg viewBox="0 0 550 '+height+'" aria-label="Ingressi di '+target+'"><circle cx="275" cy="'+cy+'" r="60" fill="#ecf4f4"/>';
 for(let k=0;k<edges.length;k++){
   const e=edges[k],left=k<split,n=left?split:edges.length-split,j=left?k:k-split;
   const side=left?-1:1, frac=n===1?0:(j/(n-1)-.5)*2;
   const y=cy+frac*Math.min(cy-15,(n-1)*25), x=275+side*181, theta=frac*Math.min(1.11,(n-1)*.14);
   const cx=275+side*57*Math.cos(theta),ey=cy+57*Math.sin(theta);
   const color=colors[e.type], dash=e.type==='fn'?'6 4':(e.type==='fp'?'2 3':'none');
   const px=cx+side*7*Math.cos(theta),py=ey+7*Math.sin(theta);
   const path='M '+x+' '+y+' C '+(x-side*47)+' '+y+' '+(cx+side*48*Math.cos(theta))+' '+(ey+48*Math.sin(theta))+' '+px+' '+py;
   const dot=e.type==='tp'?'<circle r="4.3"/>':e.type==='fp'?'<path d="M 0 -5 L -5 4 H 5 Z"/>':'<path d="M 0 -5 L -5 0 L 0 5 L 5 0 Z"/>';
   svg+='<g data-source="'+e.s+'" class="arm '+e.type+'"><title>'+e.s+' → '+target+' · '+texts[e.type]+' · β '+beta(e.b)+'</title>';
   svg+='<path d="'+path+'" stroke="transparent" fill="none" stroke-width="9"/><path class="wire" d="'+path+'" stroke="'+color+'" stroke-width="1.25" fill="none" stroke-dasharray="'+dash+'"/>';
   svg+='<polygon points="'+cx+','+ey+' '+(px-2.7*Math.sin(theta))+','+(py+2.7*side*Math.cos(theta))+' '+(px+2.7*Math.sin(theta))+','+(py-2.7*side*Math.cos(theta))+'" fill="'+color+'"/>';
   svg+='<rect class="bg" x="'+(left?0:448)+'" y="'+(y-10)+'" width="102" height="20" rx="4" fill="transparent"/>';
   svg+='<g transform="translate('+x+','+y+')" fill="'+color+'">'+dot+'</g><text x="'+(x+side*12)+'" y="'+(y+4.7)+'" text-anchor="'+(left?'end':'start')+'" font-size="13.8" class="label">'+e.s+'</text></g>';
 }
 svg+='<circle cx="275" cy="'+cy+'" r="49" fill="#163a4e"/><text x="275" y="'+(cy-3)+'" text-anchor="middle" fill="#fff" font-weight="700" font-size="18">'+target+'</text><text x="275" y="'+(cy+16)+'" text-anchor="middle" fill="#d2eceb" font-size="12">bersaglio</text></svg>';
 $('chart').innerHTML=svg;
 document.querySelectorAll('.arm').forEach(el=>{el.onclick=()=>highlight(el.dataset.source)});
}
function local(){
 const target=$('target').value;
 const n=type=>list.filter(e=>e.type===type).length;
 $('filters').innerHTML=Object.keys(labels).map(k=>'<button class="'+k+'" data-type="'+k+'" aria-pressed="'+(k===category)+'"><i aria-hidden="true">'+symbols[k]+'</i>'+labels[k]+' <b>'+(k==='all'?list.length:n(k))+'</b></button>').join('');
 $('filters').querySelectorAll('button').forEach(el=>el.onclick=()=>{category=el.dataset.type;local();$('filters').querySelector('[data-type="'+category+'"]').focus()});
 view=category==='all'?list:list.filter(e=>e.type===category);
 diagram(target);
 $('scroll').scrollTop=0;
 $('rows').innerHTML=view.map(d=>'<tr data-source="'+d.s+'" class="'+d.type+'"><td>'+d.rank+'</td><td><button class="src" aria-label="Esamina '+d.s+'">'+d.s+'</button></td><td>'+beta(d.b)+'</td><td>'+beta(d.w)+'</td><td><span class="code" title="'+texts[d.type]+'">'+symbols[d.type]+' '+codes[d.type]+'</span></td></tr>').join('')||'<tr><td colspan="5">Nessuna sorgente per questo filtro.</td></tr>';
 $('rows').querySelectorAll('tr[data-source]').forEach(row=>row.onclick=()=>highlight(row.dataset.source,false));
 $('edge').textContent='Seleziona un altro filtro per vedere le sorgenti.';
 const suggested=view.find(d=>d.type!=='tn')||view[0];
 if(suggested)highlight(suggested.s);
 document.querySelectorAll('.arm').forEach(el=>el.classList.remove('dim'));
 const status=n('tp')+n('fp')===0?'La soglia non seleziona alcun ingresso per '+target+'. ':n('tp')+n('fn')===0?'Nel grafo TVB questa regione non ha ingressi da altre regioni. ':'';
 $('localnote').textContent=status+'Le frecce indicano ingressi ritrovati (VP), aggiunti (FP) o mancati (FN). Le assenze concordi (VN) compaiono solo nella tabella. Seleziona una sorgente nel diagramma o nella tabella per leggerne i valori.';
}
function render(){
 const target=$('target').value, model=$('model').value, t=names.indexOf(target), m=data.metrics[key()];
 $('hours').innerHTML=times.map(a=>'<button aria-pressed="'+(h===a)+'" data-h="'+a+'">'+a+' ms</button>').join('');
 $('hours').querySelectorAll('button').forEach(el=>el.onclick=()=>{choose(model,+el.dataset.h);$('hours').querySelector('[data-h="'+h+'"]').focus()});
 $('method').textContent=modes[model][1]+' L’intervallo h separa lo stato iniziale dalla misura successiva.';
 list=names.filter(s=>s!==target).map((s,k)=>{
    const i=t*(N-1)+k, selected=m.selected[i]==='1', w=data.w[i];
    return {s,w,b:m.beta[i],type:w>0?(selected?'tp':'fn'):(selected?'fp':'tn')};
 }).sort((a,b)=>Math.abs(b.b)-Math.abs(a.b));
 list.forEach((v,i)=>v.rank=i+1);
 const count=s=>list.filter(d=>s.includes(d.type)).length;
 $('region').textContent='Ingressi di '+target;
 $('summary').textContent=count(['tp','fp'])+' selezionati dal modello · '+count(['tp','fn'])+' presenti in TVB · '+count(['tp'])+' in comune';
 local();
 $('threshold').innerHTML='<b>'+modes[model][0]+' · '+h+' ms.</b> '+(m.cut===null?'La previsione in validazione ha favorito il modello senza connessioni interregionali.':'La validazione ha selezionato il '+m.quantile+'° percentile di |β|. Sono stati mantenuti '+fmt(m.edges)+' archi con |β| ≥ '+beta(m.cut)+' circa.');
 $('matrix').innerHTML='<thead><tr><th>Modello</th>'+times.map(v=>'<th>'+v+' ms</th>').join('')+'</tr></thead><tbody>'+Object.keys(modes).map(k=>'<tr><th>'+modes[k][0]+'</th>'+times.map(v=>{
   const a=data.metrics[k+'_'+v].ap, on=(h===v&&k===model);
   return '<td><button data-m="'+k+'" data-v="'+v+'" aria-label="'+modes[k][0]+', '+v+' ms, AP '+number(a)+'" aria-pressed="'+on+'" style="background:'+(on?'#153347':'rgba(0,104,98,'+Math.max(.05,(a-.24)*.54)+')')+'">'+number(a)+'</button></td>';
 }).join('')+'</tr>').join('')+'</tbody>';
 $('matrix').querySelectorAll('button').forEach(el=>el.onclick=()=>{choose(el.dataset.m,+el.dataset.v);$('matrix').querySelector('[aria-pressed=true]').focus()});
 $('metrics').innerHTML=[['Archi selezionati',fmt(m.edges)],['Archi ritrovati',fmt(m.tp)],['RMSE di test',number(m.rmse,5)],['Precisione',pct(m.precision)],['Sensibilità',pct(m.recall)],['F1',number(m.f1)]].map(d=>'<div><span>'+d[0]+'</span><b>'+d[1]+'</b></div>').join('');
 $('prev').textContent=number((m.tp+m.fn)/data.w.length)+' ('+fmt(m.tp+m.fn)+' su '+fmt(data.w.length)+')';
}
render();
</script></body></html>"""

if __name__=='__main__':
    dst=ROOT/'Esplora_grafo.html'
    dst.write_text(HTML.replace('__PAYLOAD__',load_data()),encoding='utf-8')
    print(f'{dst.name} generated ({dst.stat().st_size:,} bytes)')
