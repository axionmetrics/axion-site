/* Axion Metrics — shared chrome. Injects nav+footer, wires tabs, basis toggle (Ετήσια/Εξάμηνο),
   και GR/EN toggle. Τα κείμενα είναι δίγλωσσα· η γλώσσα έρχεται από το AX_I18N (ή localStorage). */
(function(){
 function curLang(){ try{ return window.AX_I18N?window.AX_I18N.lang:(localStorage.getItem('am-lang')||'el'); }catch(e){ return 'el'; } }
 function L(o){ var l=curLang(); return (o&&o[l]!=null)?o[l]:(o&&o.el!=null?o.el:''); }
 function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }

 const NAV=[
   {g:{el:'Εταιρείες',en:'Companies'},items:[
     [{el:'Σελίδα εταιρείας',en:'Company page'},'/company/'],
     [{el:'Σύγκριση εταιρειών',en:'Compare companies'},'/compare/'],
     [{el:'Κατατάξεις / League tables',en:'Rankings / League tables'},'/rankings/'],
     [{el:'Τελευταία αποτελέσματα',en:'Latest results'},'/apotelesmata/']]},
   {g:{el:'Κλάδοι',en:'Sectors'},items:[
     [{el:'Ευρετήριο κλάδων',en:'Sector index'},'/sectors/'],
     [{el:'Σελίδα κλάδου',en:'Sector page'},'/sector/']]},
   {g:{el:'Αγορά',en:'Market'},items:[
     [{el:'Αναθεωρήσεις δεικτών',en:'Index reviews'},'/index-reviews/'],
     [{el:'Γεγονότα αγοράς',en:'Market events'},'/market-events/'],
     [{el:'Short θέσεις',en:'Short positions'},'/short-positions/']]},
   {g:{el:'Σχετικά',en:'About'},items:[
     [{el:'Μεθοδολογία & δείκτες',en:'Methodology & ratios'},'/methodology/'],
     [{el:'Περί',en:'About the project'},'/about/'],
     [{el:'Όροι χρήσης',en:'Terms of use'},'/terms/']]}
 ];
 var NAV_ACTIVE=(typeof window.NAV_ACTIVE==='number')?window.NAV_ACTIVE:0;
 var NAV_CUR=window.NAV_CUR||(NAV[NAV_ACTIVE]&&NAV[NAV_ACTIVE].items[0][0].el);

 var FT={
   tag:{el:'Θεμελιώδης ανάλυση για εισηγμένες του Χρηματιστηρίου Αθηνών — δείκτες, σύγκριση κλάδου, ποιότητα & δυναμική.',
        en:'Fundamental analysis for companies listed on the Athens Stock Exchange — ratios, sector comparison, quality & momentum.'},
   bot:{el:'Δεν αποτελεί επενδυτική συμβουλή',en:'Not investment advice'}
 };

 /* §125 — στοιχεία επικοινωνίας: εικονίδιο στο header, στήλη στο footer.
    ΜΙΑ πηγή για τη διεύθυνση — header, footer και μελλοντικές χρήσεις διαβάζουν από εδώ. */
 var MAIL='info@axionmetrics.gr';
 var MAILSVG='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M3 7l9 6 9-6"/></svg>';
 var CT={
   h:{el:'Επικοινωνία',en:'Contact'},
   sub:{el:'Για διορθώσεις στοιχείων, ερωτήσεις μεθοδολογίας ή συνεργασία.',
        en:'For data corrections, methodology questions or collaboration.'},
   aria:{el:'Επικοινωνία με email',en:'Contact by email'}
 };
 var BASIS={ annual:{el:'Ετήσια',en:'Annual'}, interim:{el:'Εξάμηνο',en:'Interim'},
   soon:{el:'σύντομα',en:'soon'}, soonT:{el:'Σύντομα διαθέσιμο',en:'Coming soon'},
   aria:{el:'Βάση δεδομένων',en:'Data basis'},
   annualOnly:{el:'Ετήσια στοιχεία',en:'Annual figures'} };

 /* §118 — επιλογή γλώσσας με σημαίες: και οι δύο πάντα ορατές, η τρέχουσα ανενεργή */
 var LANGHTML="<div class=\"langflags\" role=\"group\" aria-label=\"Language\"><button type=\"button\" data-langset=\"el\" title=\"Ελληνικά\" aria-label=\"Ελληνικά\"><svg viewBox=\"0 0 27 18\" aria-hidden=\"true\"><rect width=\"27\" height=\"18\" fill=\"#fff\"/><g fill=\"#0D5EAF\"><rect width=\"27\" height=\"2\"/><rect width=\"27\" height=\"2\" y=\"4\"/><rect width=\"27\" height=\"2\" y=\"8\"/><rect width=\"27\" height=\"2\" y=\"12\"/><rect width=\"27\" height=\"2\" y=\"16\"/></g><rect width=\"10\" height=\"10\" fill=\"#0D5EAF\"/><path d=\"M0 4h10v2H0z M4 0h2v10H4z\" fill=\"#fff\"/><rect width=\"27\" height=\"18\" fill=\"none\" stroke=\"rgba(0,0,0,.18)\"/></svg></button><button type=\"button\" data-langset=\"en\" title=\"English\" aria-label=\"English\"><svg viewBox=\"0 0 60 30\" aria-hidden=\"true\"><clipPath id=\"axukj\"><path d=\"M30,15 h30 v15 z v15 h-30 z h-30 v-15 z v-15 h30 z\"/></clipPath><rect width=\"60\" height=\"30\" fill=\"#012169\"/><path d=\"M0,0 L60,30 M60,0 L0,30\" stroke=\"#fff\" stroke-width=\"6\"/><path d=\"M0,0 L60,30 M60,0 L0,30\" clip-path=\"url(#axukj)\" stroke=\"#C8102E\" stroke-width=\"4\"/><path d=\"M30,0 v30 M0,15 h60\" stroke=\"#fff\" stroke-width=\"10\"/><path d=\"M30,0 v30 M0,15 h60\" stroke=\"#C8102E\" stroke-width=\"6\"/><rect width=\"60\" height=\"30\" fill=\"none\" stroke=\"rgba(0,0,0,.18)\" stroke-width=\"2\"/></svg></button></div>";
 var NAVHTML="<nav class=\"site-nav\">\n <div class=\"bar1\"><a class=\"lock\" href=\"/\"><span class=\"am\">A<i>M</i></span><span class=\"lrule\"></span><span class=\"lname\"><span class=\"wm\">AXION <i>METRICS</i></span><span class=\"tag\">ΜΕΤΡΟΝ ΑΞΙΟΝ</span></span></a><ul class=\"tabs\" id=\"navtabs\"></ul><div class=\"am-right\"><div class=\"am-basis\" id=\"ambasis\"></div>"+LANGHTML+"<span class=\"mrule\"></span><a class=\"am-mail\" id=\"ammail\" href=\"mailto:"+MAIL+"\">"+MAILSVG+"</a></div></div>\n <div class=\"bar2\" id=\"navbar2\"></div>\n <div class=\"am-ev\" id=\"amev\" hidden></div>\n</nav>";

 function footerHTML(){
   /* Οι στήλες παράγονται ΑΠΟ ΤΟΝ ΙΔΙΟ πίνακα NAV με το header — καμία χειροκίνητη λίστα,
      άρα header και footer δεν μπορούν να ξεσυγχρονιστούν. */
   var cols='';
   for(var i=0;i<NAV.length;i++){
     var g=NAV[i], links='';
     for(var j=0;j<g.items.length;j++){ links+='<a href="'+g.items[j][1]+'">'+esc(L(g.items[j][0]))+'</a>'; }
     cols+='<div class="fcol"><h4>'+esc(L(g.g))+'</h4>'+links+'</div>';
   }
   /* §125 — η στήλη «Επικοινωνία» μπαίνει ΤΕΛΕΥΤΑΙΑ, μετά τις ομάδες του NAV.
      Το email ΦΕΥΓΕΙ από την κάτω γραμμή ώστε να μην εμφανίζεται δύο φορές. */
   cols+='<div class="fcol fcontact"><h4>'+esc(L(CT.h))+'</h4>'
        +'<a href="mailto:'+MAIL+'">'+MAILSVG+esc(MAIL)+'</a>'
        +'<div class="sub">'+esc(L(CT.sub))+'</div></div>';
   return "<footer class=\"site-ft\"><div class=\"in\">"
     +"<div class=\"fbrand\"><div class=\"flogo\">AXION<i>METRICS</i></div><div class=\"ftag\">"+esc(L(FT.tag))+"</div></div>"
     +cols
     +"</div><div class=\"fbot\">© 2026 Axion Metrics · "+esc(L(FT.bot))+"</div></footer>";
 }


 function mount(){
   var nm=document.getElementById('am-nav');
   if(nm){nm.outerHTML=NAVHTML;} else if(!document.querySelector('.site-nav')){document.body.insertAdjacentHTML('afterbegin',NAVHTML);}
   var fm=document.getElementById('am-foot');
   if(fm){fm.outerHTML=footerHTML();} else if(!document.querySelector('.site-ft')){document.body.insertAdjacentHTML('beforeend',footerHTML());}
   syncLangFlags();
 }
 function align(){
   var tabs=document.getElementById('navtabs'), bar2=document.getElementById('navbar2');
   if(!tabs||!bar2) return;
   if(innerWidth<=820){bar2.style.paddingLeft='';return;}
   var at=tabs.querySelector('li.on'), fa=bar2.querySelector('a'); if(!at||!fa)return;
   var ts=getComputedStyle(at), fs=getComputedStyle(fa);
   var off=(at.getBoundingClientRect().left+parseFloat(ts.paddingLeft))-(bar2.getBoundingClientRect().left+parseFloat(fs.paddingLeft));
   bar2.style.paddingLeft=Math.max(0,off)+'px';
 }
 function buildNav(){
   var tabs=document.getElementById('navtabs'), bar2=document.getElementById('navbar2');
   if(!tabs||!bar2) return;
   tabs.innerHTML=NAV.map(function(s,i){return '<li data-i="'+i+'" class="'+(i===NAV_ACTIVE?'on':'')+'">'+esc(L(s.g))+'</li>';}).join('');
   bar2.innerHTML=NAV[NAV_ACTIVE].items.map(function(it){return '<a href="'+it[1]+'" class="'+(it[0].el===NAV_CUR?'cur':'')+'">'+esc(L(it[0]))+'</a>';}).join('');
   if(!buildNav._wired){
     tabs.addEventListener('click',function(e){var li=e.target.closest('li');if(li){var g=NAV[+li.dataset.i];if(g&&g.items[0])location.href=g.items[0][1];}});
     addEventListener('resize',align); addEventListener('load',align);
     addEventListener('resize',setScrollPad); addEventListener('load',setScrollPad);
     if(document.fonts&&document.fonts.ready)document.fonts.ready.then(align);
     buildNav._wired=true;
   }
   align();
 }
 function curBasis(hasInterim){
   var b='annual';
   try{var u=new URLSearchParams(location.search).get('basis'); b=u||localStorage.getItem('am-basis')||'annual';}catch(e){}
   if(b==='interim'&&!hasInterim) b='annual';
   return b;
 }
 function basisSegHTML(cur,hasInterim){
   return '<div class="seg" role="group" aria-label="'+esc(L(BASIS.aria))+'">'
     +'<button type="button" data-b="annual" class="'+(cur==='annual'?'on':'')+'">'+esc(L(BASIS.annual))+'</button>'
     +'<button type="button" data-b="interim" class="'+(cur==='interim'?'on':'')+'"'+(hasInterim?'':' disabled title="'+esc(L(BASIS.soonT))+'"')+'>'+esc(L(BASIS.interim))+(hasInterim?'':'<span class="soon">'+esc(L(BASIS.soon))+'</span>')+'</button>'
     +'</div>';
 }
 function wireBasis(el,cur){
   el.querySelectorAll('button[data-b]').forEach(function(btn){
     btn.addEventListener('click',function(){
       if(btn.disabled) return;
       var nb=btn.dataset.b; if(nb===cur) return;
       try{localStorage.setItem('am-basis',nb);}catch(e){}
       try{var url=new URL(location.href); url.searchParams.set('basis',nb); history.replaceState(null,'',url);}catch(e){}
       document.dispatchEvent(new CustomEvent('axion:basischange',{detail:{basis:nb}}));
       renderBasis();
     });
   });
 }
 function renderBasis(){
   var bases=(window.AXION&&window.AXION.meta&&window.AXION.meta.bases)||['annual'];
   var hasInterim=bases.indexOf('interim')>-1;
   var cur=curBasis(hasInterim);
   var nav=document.getElementById('ambasis');
   // §35 — ΠΡΟΣΟΧΗ: το AX_NO_BASIS σημαίνει «όχι διακόπτης ΣΤΟ NAV» — οι περισσότερες
   // σελίδες τον μεταφέρουν στο σώμα (#ambasis-page). Η στατική ένδειξη μπαίνει ΜΟΝΟ με
   // ρητό AX_ANNUAL_ONLY (Κλάδοι/Κλάδος): συνειδητή απόφαση ότι τα εξαμηνιαία δεν έχουν
   // νόημα σε επίπεδο κλάδου — το λέμε, αντί να αφήνουμε τον χρήστη να μαντεύει.
   // Τα «Γεγονότα αγοράς» / «Αναθεωρήσεις δεικτών» ΔΕΝ παίρνουν ένδειξη: είναι
   // χρονολόγια γεγονότων, δεν είναι ούτε ετήσια ούτε εξαμηνιαία μεγέθη.
   if(nav){ if(window.AX_NO_BASIS){
              nav.innerHTML = window.AX_ANNUAL_ONLY
                ? '<span class="fixedbasis">'+esc(L(BASIS.annualOnly))+'</span>' : '';
            } else { nav.innerHTML=basisSegHTML(cur,hasInterim); wireBasis(nav,cur); } }
   var page=document.getElementById('ambasis-page');
   if(page){ page.innerHTML=basisSegHTML(cur,hasInterim); wireBasis(page,cur); }
 }

 /* §119 — η κολλητή κεφαλίδα ψήλωσε· τα in-page scroll (#anchors, scrollIntoView)
    πρέπει να σταματούν ΚΑΤΩ από αυτήν, αλλιώς ο στόχος κρύβεται από πίσω της */
 function setScrollPad(){
   var n=document.querySelector('.site-nav'); if(!n) return;
   document.documentElement.style.scrollPaddingTop=Math.round(n.getBoundingClientRect().height)+8+'px';
 }
 /* §119 — λωρίδα «Τελευταία γεγονότα»: τα 15 νεότερα εταιρικά γεγονότα, συνεχής κύλιση */
 var EV_T={el:'Τελευταία γεγονότα',en:'Latest events'};
 /* §166 — 71,9 px/s = η ταχύτητα που επέλεξε ο user στην αρχική (--sp 41,5s
    για διαδρομή 2.983px). Η ΔΙΑΡΚΕΙΑ μένει υπολογισμένη από το πλάτος (§119.3). */
 var EV_PREV={el:'Προηγούμενα',en:'Previous'},
     EV_NEXT={el:'Επόμενα',en:'Next'};
 var EV_N=15, EV_PXS=71.9, EV_PXS_M=40;   /* §268: κινητό (≤560px) 40 px/s, όπως η αρχική (§265) */
 var MON_EL=['Ιανουαρίου','Φεβρουαρίου','Μαρτίου','Απριλίου','Μαΐου','Ιουνίου',
              'Ιουλίου','Αυγούστου','Σεπτεμβρίου','Οκτωβρίου','Νοεμβρίου','Δεκεμβρίου'];
 var MON_EN=['January','February','March','April','May','June','July','August',
             'September','October','November','December'];
 function evDate(iso){ var m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(iso||'');
   return m ? (m[3]+'.'+m[2]) : ''; }
 function evLong(iso){ var m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(iso||''); if(!m) return '';
   var i=+m[2]-1;
   return curLang()==='en' ? (MON_EN[i]+' '+(+m[3])+', '+m[1])
                           : ((+m[3])+' '+MON_EL[i]+' '+m[1]); }
 /* ΣΥΝΤΟΜΕΥΣΗ ΠΕΡΙΓΡΑΦΗΣ — ΙΔΙΟΙ κανόνες με τη brief() της αρχικής (index.html· συγχρονισμός §183): η λωρίδα δείχνει ΤΗΝ ΠΡΑΞΗ,
    όχι την περιγραφή της. ⚠ ΜΗ ΒΑΖΕΙΣ \b ΣΕ ΕΛΛΗΝΙΚΑ: το \b της JavaScript
    είναι ASCII και δεν πιάνει μετά από «ού»/«ών». */
 function evBrief(s){
   s=String(s||'');
   /* §180 — σύντομη παρένθεση που ΕΠΑΝΑΛΑΜΒΑΝΕΙ την πράξη φεύγει ΠΡΙΝ το κόψιμο,
      αλλιώς το « (» κόβει εκεί και χάνεται το ποσό. */
   s=s.replace(/\s+\([^)]{1,24}\)(?=\s)/,'');
   s=s.split(/\s+[—–]\s+|\s+\(/)[0].trim();
   s=s.replace(/^Εισαγωγή\s+προς\s+διαπραγμάτευση\s+στη/,'Εισαγωγή στη');
   s=s.replace(/^Παύση\s+διαπραγμάτευσης/,'Παύση');
   s=s.replace(/\s+(με|από)\s+απορρόφηση\s+.*$/,'');
   s=s.replace(/\s+λόγω\s+απορρόφησης\s+.*$/,' λόγω απορρόφησης');
   s=s.replace(/\s+με\s+κεφαλαιοποίηση\s+αποθεματικ\S*.*$/,' από αποθεματικό');
   /* §180 — «μεικτά/καθαρά …» και «από τα κέρδη …»: φορολογική/λογιστική λεπτομέρεια */
   s=s.replace(/\s+(μεικτ[άό]|καθαρ[άό])(\s.*)?$/,'');
   s=s.replace(/\s+από\s+τα?\s+κέρδη\s+.*$/,'');
   s=s.replace(/\s+από\s+κέρδη\s+παρελθουσών\s+χρήσεων.*$/,'');
   s=s.replace(/\s+υπέρ\s+το\s+άρτιο.*$/,'');
   s=s.replace(/\s+(κατόπιν|σύμφωνα\s+με|βάσει|δυνάμει)\s+.*$/,'');
   s=s.replace(/^Διαγραφή\s+των\s+/,'Διαγραφή ');
   s=s.replace(/\s+από\s+(το|την)\s+Euronext[^,]*$/,'');
   s=s.replace(/\s+Euronext\s+Athens\s*$/,'');
   s=s.replace(/^(Προσωρινό\s+μέρισμα|Προμέρισμα|Μέρισμα)\s+χρήσης\s+\d{4}\s+/,'$1 ');
   /* §265/§268 — ΠΟΛΥ συνοπτική: πράξη + ποσό/τιμή (ίδιοι κανόνες με τη brief() της αρχικής) */
   s=s.split(/\s*·\s*|,\s+/)[0];
   s=s.replace(/^Μέρισμα\s+χρήσης\s+\S+\s+(?=[€$])/,'Μέρισμα ');
   s=s.replace(/^Προσωρινό\s+μέρισμα/,'Προμέρισμα');
   s=s.replace(/\/μετοχή/g,'');
   s=s.replace(/\s+χωρίς\s+παρακράτηση.*$/,'');
   s=s.replace(/\s+(μικτ|μεικτ|καθαρ)[άόή]?$/,'');
   s=s.replace(/\s+(για|ως|λόγω)\s+.*$/,'');
   s=s.replace(/^Μείωση\s+μετοχικού\s+κεφαλαίου\s+με\s+μείωση\s+ονομαστικής\s+αξίας/,'Μείωση ον. αξίας');
   s=s.replace(/^Αύξηση\s+μετοχικού\s+κεφαλαίου\s+με\s+αύξηση\s+ονομαστικής\s+αξίας/,'Αύξηση ον. αξίας');
   s=s.replace(/\s+με\s+κεφαλαιοποίηση\s+.*$/,' με κεφαλαιοποίηση');
   s=s.replace(/\s+νέων\s+μετοχών$/,' νέες μετοχές').replace(/^Έκδοση\s+([\d.]+)\s+νέες μετοχές$/,'Έκδοση $1 νέων μετοχών');
   s=s.replace(/\s*[,·]\s*$/,'').trim();
   if(s.length>44){ var c=s.slice(0,44); c=c.slice(0,Math.max(c.lastIndexOf(' '),20)); s=c.replace(/[\s,·—–-]+$/,'')+'…'; }
   return s;
 }
 /* Η ΔΙΑΡΚΕΙΑ υπολογίζεται από το ΠΡΑΓΜΑΤΙΚΟ πλάτος του περιεχομένου, όχι σταθερή:
    αλλιώς μια μέρα με μακροσκελή κείμενα γεγονότων θα έτρεχε τη λωρίδα πιο γρήγορα
    από μια μέρα με σύντομα. Έτσι τα px/s μένουν σταθερά. */
 function evDur(el){
   var tr=el.querySelector('.track'); if(!tr) return;
   var mob=false; try{ mob=window.matchMedia('(max-width:560px)').matches; }catch(_){}
   var d=(tr.scrollWidth/2)/(mob?EV_PXS_M:EV_PXS);
   if(d>0) el.style.setProperty('--amev-dur', d.toFixed(1)+'s');
 }
 function renderEvents(){
   var el=document.getElementById('amev'); if(!el) return;
   var src=(window.AXION&&window.AXION.marketEvents)||[];
   var E=src.slice(0,EV_N);
   if(!E.length){ el.hidden=true; el.innerHTML=''; return; }
   var one=E.map(function(e){
     var inner='<span class="h"><i class="k '+esc(e.t)+'"></i>'+esc(e.co||e.tk||'')
             + '<em>'+evDate(e.d)+'</em></span>'
             + '<span class="x">'+esc(evBrief(e.x))+'</span>';
     /* §171 — βλ. render.js: προορισμός η αναλυτική γραμμή του γεγονότος. */
     var href=(e.id!==undefined&&e.id!==null)
            ? '/market-events/#ev'+encodeURIComponent(e.id)
            : ((typeof AX_CO==='function'&&e.tk)?AX_CO(e.tk):null);
     return href ? '<a class="ev" href="'+href+'">'+inner+'</a>'
                 : '<span class="ev">'+inner+'</span>';
   }).join('');
   el.innerHTML='<div class="elab"><span class="live"></span>'
              + '<span class="t">'+esc(L(EV_T))+'</span>'
              + '<span class="dt">'+esc(evLong(E[0].d))+'</span></div>'
              + '<div class="eview"><div class="track">'+one+one+'</div></div>'
              + '<div class="t-nav"><button type="button" aria-label="'+esc(L(EV_PREV))+'">‹</button>'
              + '<button type="button" aria-label="'+esc(L(EV_NEXT))+'">›</button></div>';
   el.hidden=false;
   evDur(el); setScrollPad(); evArrows(el);
   // οι γραμματοσειρές φορτώνουν αργότερα και αλλάζουν το πλάτος -> ξαναμέτρηση
   try{ if(document.fonts&&document.fonts.ready) document.fonts.ready.then(function(){ evDur(el); setScrollPad(); }); }catch(_){}
   if(!window.__amevR){ window.__amevR=1; var to=0;
     window.addEventListener('resize',function(){ clearTimeout(to); to=setTimeout(function(){ var e2=document.getElementById('amev'); if(e2) evDur(e2); },200); }); }
 }
 /* ΒΕΛΑΚΙΑ — ΣΚΡΟΛΑΡΙΣΜΑ ΤΟΥ ΧΡΟΝΟΥ ΤΗΣ ΚΙΝΗΣΗΣ, όχι ανάληψη της θέσης από JS:
    ΚΡΑΤΗΜΑ (§170, 05/11/2026): όσο κρατάς πατημένο ένα βελάκι, η λωρίδα
    επιταχύνει ομαλά προς εκείνη την πλευρά· αφήνεις και γυρίζει στην κανονική
    ροή. «›» σπρώχνει τη λωρίδα ΔΕΞΙΑ, «‹» ΑΡΙΣΤΕΡΑ.
    Αλλάζει ΜΟΝΟ ο playbackRate του ίδιου animation (amEvRoll) — η θέση δεν
    περνά ποτέ στη JavaScript, άρα η κίνηση μένει στη μονάδα γραφικών.
    ⚠ Αρνητικός ρυθμός οδηγεί το currentTime στο 0 και το animation τελειώνει·
    η evGuard() το κρατά ψηλά προσθέτοντας περιόδους (αόρατο, η λίστα είναι
    διπλασιασμένη).
    ⚠ prefers-reduced-motion: animation:none· τα βελάκια κρύβονται. */
 var EV_HOLD=3.5;
 var EV_RM=false; try{ EV_RM=window.matchMedia('(prefers-reduced-motion:reduce)').matches; }catch(_){}
 function evAnim(){
   var tr=document.querySelector('#amev .track'); if(!tr) return null;
   var al=[]; try{ al=tr.getAnimations?tr.getAnimations():[]; }catch(_){ return null; }
   for(var i=0;i<al.length;i++) if(al[i].animationName==='amEvRoll') return al[i];
   return al[0]||null;
 }
 function evAnimDur(an){
   var tim=(an&&an.effect&&an.effect.getComputedTiming)?an.effect.getComputedTiming():null;
   var d=tim?tim.duration:0;
   return (typeof d==='number'&&isFinite(d)&&d>0)?d:0;
 }
 function evGuard(an,dur){
   if(!an||!dur) return;
   var t=Number(an.currentTime)||0;
   if(t<dur*2) an.currentTime=t+dur*60;
   else if(t>dur*600) an.currentTime=t-dur*500;
 }
 var evSt={raf:0};
 function evRamp(to,ms){
   var an=evAnim(), dur=evAnimDur(an); if(!an||!dur) return;
   var from=Number(an.playbackRate), t0=0;
   if(evSt.raf){ cancelAnimationFrame(evSt.raf); evSt.raf=0; }
   function fr(now){
     if(!t0) t0=now;
     var p=(now-t0)/ms; if(p>1) p=1;
     an.playbackRate=from+(to-from)*(1-Math.pow(1-p,3));
     evGuard(an,dur);
     evSt.raf = p<1 ? requestAnimationFrame(fr) : 0;
   }
   evSt.raf=requestAnimationFrame(fr);
 }
 function evArrows(el){
   var nv=el.querySelector('.t-nav'); if(!nv) return;
   if(EV_RM){ nv.style.display='none'; return; }
   var b=nv.querySelectorAll('button'), held=0;
   function go(r){ held=r; evRamp(r,240); }
   function stop(){ if(!held) return; held=0; evRamp(1,420); }
   var pair=[[b[0],EV_HOLD],[b[1],-EV_HOLD]];
   for(var i=0;i<pair.length;i++)(function(btn,rate){
     if(!btn) return;
     btn.addEventListener('pointerdown', function(e){ e.preventDefault(); go(rate); });
     btn.addEventListener('pointerup', stop);
     btn.addEventListener('pointerleave', stop);
     btn.addEventListener('pointercancel', stop);
     btn.addEventListener('keydown', function(e){
       if(e.key!=='Enter' && e.key!==' ') return;
       e.preventDefault(); go(rate); setTimeout(stop,450);
     });
   })(pair[i][0], pair[i][1]);
   window.addEventListener('pointerup', stop);
   window.addEventListener('blur', stop);
   setInterval(function(){ if(!evSt.raf){ var a=evAnim(); evGuard(a,evAnimDur(a)); } }, 2000);
 }
 function syncLangFlags(){
   var mm=document.getElementById('ammail');
   if(mm){ mm.title=MAIL; mm.setAttribute('aria-label', L(CT.aria)+': '+MAIL); }
   var l=curLang(), bs=document.querySelectorAll('.langflags button[data-langset]');
   for(var i=0;i<bs.length;i++){
     if(bs[i].getAttribute('data-langset')===l){ bs[i].setAttribute('aria-current','true'); bs[i].disabled=true; }
     else { bs[i].removeAttribute('aria-current'); bs[i].disabled=false; }
   }
 }
 // fallback: αν ΔΕΝ υπάρχει AX_I18N, το κουμπί διαχειρίζεται μόνο του τη γλώσσα
 document.addEventListener('click',function(e){
   var b=e.target.closest && e.target.closest('.langflags button[data-langset]');
   if(b && !window.AX_I18N){
     e.preventDefault();
     var nl=b.getAttribute('data-langset');
     if(nl===curLang()) return;
     try{localStorage.setItem('am-lang',nl);}catch(_){}
     document.dispatchEvent(new CustomEvent('axion:langchange',{detail:{lang:nl}}));
   }
 });
 function relocalize(){ buildNav(); renderBasis(); renderEvents(); var f=document.querySelector('.site-ft'); if(f) f.outerHTML=footerHTML(); syncLangFlags(); }
 document.addEventListener('axion:langchange', relocalize);

 function injectAnalytics(){
   if(document.getElementById('cf-beacon')) return;
   var s=document.createElement('script');
   s.id='cf-beacon'; s.defer=true;
   s.src='https://static.cloudflareinsights.com/beacon.min.js';
   s.setAttribute('data-cf-beacon','{"token": "a9e573e27dd34f6784b7df2d706c1bee"}');
   document.head.appendChild(s);
 }
 /* §272 — «χάπι» επιλογής (.am-fp): ο ΠΡΑΓΜΑΤΙΚΟΣ <select> μένει από κάτω (αόρατος, πάνω
    σε όλο το χάπι) — πληκτρολόγιο, αναγνώστες οθόνης και κινητό δουλεύουν με το εγγενές μενού.
    Σε υπολογιστή (ποντίκι) ανοίγει δικό μας μενού· η επιλογή γράφεται στο select και ρίχνει
    κανονικό «change», άρα οι υπάρχοντες χειριστές των σελίδων δεν αλλάζουν. Το κείμενο του
    χαπιού (.v) συγχρονίζεται με το επιλεγμένο option σε κάθε αλλαγή του DOM. */
 var FP_FINE=!!(window.matchMedia&&matchMedia('(hover:hover) and (pointer:fine)').matches),
     fpPop=null, fpSel=null, fpRaf=0;
 function fpSync(){ fpRaf=0;
   var ss=document.querySelectorAll('.am-fp>select');
   for(var i=0;i<ss.length;i++){ var s=ss[i], v=s.parentNode.querySelector('.v'); if(!v) continue;
     var o=s.options[s.selectedIndex], t=o?o.text:''; if(v.textContent!==t) v.textContent=t; } }
 function fpLater(){ if(!fpRaf) fpRaf=requestAnimationFrame(fpSync); }
 function fpClose(){ if(fpPop){ fpPop.remove(); fpPop=null; } if(fpSel){ fpSel.parentNode.classList.remove('open'); fpSel=null; } }
 function fpOpen(s){ fpClose();
   var p=document.createElement('div'); p.className='am-fpop'; p.setAttribute('role','listbox');
   for(var i=0;i<s.options.length;i++){ (function(i){ var o=s.options[i]; if(o.hidden) return;
     var d=document.createElement('div'); d.className='o'+(i===s.selectedIndex?' on':''); d.setAttribute('role','option');
     d.textContent=o.text;
     d.addEventListener('mousedown',function(e){ e.preventDefault(); e.stopPropagation();
       var ch=(s.selectedIndex!==i); s.selectedIndex=i; fpClose(); fpSync();
       if(ch) s.dispatchEvent(new Event('change',{bubbles:true})); });
     p.appendChild(d); })(i); }
   document.body.appendChild(p);
   var lab=s.parentNode, r=lab.getBoundingClientRect(), W=document.documentElement.clientWidth;
   var left=Math.max(8,Math.min(r.left, W-p.offsetWidth-8));
   p.style.left=(left+window.scrollX)+'px'; p.style.top=(r.bottom+window.scrollY+4)+'px';
   lab.classList.add('open'); fpSel=s; fpPop=p;
   var on=p.querySelector('.o.on'); if(on&&on.offsetTop>p.clientHeight-30) p.scrollTop=on.offsetTop-p.clientHeight/2; }
 document.addEventListener('mousedown',function(e){
   var s=e.target.closest&&e.target.closest('.am-fp>select');
   if(s&&FP_FINE){ e.preventDefault(); if(fpSel===s){ fpClose(); } else { s.focus(); fpOpen(s); } return; }
   if(fpPop&&!fpPop.contains(e.target)) fpClose(); });
 document.addEventListener('keydown',function(e){ if(e.key==='Escape') fpClose(); });
 window.addEventListener('resize',fpClose);
 window.addEventListener('scroll',function(){ if(fpPop) fpClose(); },{passive:true});
 document.addEventListener('change',function(e){ if(e.target.closest&&e.target.closest('.am-fp')) fpSync(); },true);
 document.addEventListener('axion:langchange',fpLater);
 document.addEventListener('click',fpLater);
 window.AM_FP={sync:fpSync};
 function fpInit(){ fpSync(); try{ new MutationObserver(fpLater).observe(document.body,{childList:true,subtree:true,characterData:true}); }catch(e){} }
 function init(){ mount(); buildNav(); renderBasis(); renderEvents(); syncLangFlags(); setScrollPad(); injectAnalytics(); fpInit(); }
 if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',init);} else {init();}
})();
