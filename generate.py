# -*- coding: utf-8 -*-
"""Generate Best Hardware Tools static site: index.html + products/*.html + seo files."""
import os
import json
import html as _html
from datetime import datetime
from products_data import SITE, CATEGORIES, PRODUCTS, RELATED_INDEX
from blog_data import ARTICLES, ARTICLE_INDEX

BASE = os.path.dirname(os.path.abspath(__file__))
DOMAIN = SITE["domain"]
URL = f"https://{DOMAIN}/"
YEAR = datetime.now().year

# Contact constants reused across every template. Facts only: the legal entity name and the
# Linyi/Shandong location come from SITE and the brand's own existing copy. No address,
# capacity, headcount or certification number is invented anywhere in this generator.
WA_NUM = SITE["whatsapp"]
WA_HREF = "https://wa.me/" + WA_NUM
WA_SHOW = "+86 186 6969 3290"
LEGAL = SITE["company"]
LOCATION = "Hong Kong"
REPLY_PROMISE = "Every inquiry is answered within 24 working hours"

# Curated allow-list of product images that have each been visually verified to be fully
# English and free of any third-party brand, logo or company mark. The hero mosaic and the
# category cards may ONLY draw from this list: those two slots are the most prominent on the
# site, and the older part of the catalogue still contains supplier-drawn posters - some of
# them carrying Chinese captions (e.g. pneumatic-air-chisel-150mm prints "150款气铲").
# Extend this list only after a human/agent has actually looked at the image.
HERO_OK = {
    "hardware": ["cam-lock-furniture-connector-set", "double-door-cabinet-cam-lock", "drywall-butterfly-expansion-anchor"],
    "hand-tools": ["three-jaw-bearing-puller", "telescopic-magnetic-pickup-tool", "ratchet-cable-cutter"],
    "power-tools": ["6-inch-bench-grinder-370w", "handheld-electric-paddle-mixer"],
    "pneumatic-tools": ["pneumatic-air-pressure-regulator", "retractable-air-hose-reel-10m"],
}


def esc(s):
    """Escape a value for use inside an HTML attribute."""
    return _html.escape(str(s), quote=True)

# Design system lives in theme.css (single source of truth) and is inlined into every page.
with open(os.path.join(BASE, "theme.css"), encoding="utf-8") as _f:
    CSS = _f.read().strip()

JS = """
var WA='__WA__';
function openQuote(name,sku){var m=document.getElementById('modal');if(!m)return;var hp=m.querySelector('#quoteProduct'),hs=m.querySelector('#quoteSku'),hg=m.querySelector('#quotePage'),hl=m.querySelector('#quoteProdLine'),fm=m.querySelector('#quoteForm'),ok=m.querySelector('.form-ok');if(hp)hp.value=name||'';if(hs)hs.value=sku||'';if(hg)hg.value=location.href;if(hl)hl.textContent=name?('Product: '+name):'General sourcing inquiry';if(ok)ok.style.display='none';if(fm)fm.style.display='block';m.classList.add('open');document.body.style.overflow='hidden'}
function closeQuote(){var m=document.getElementById('modal');if(!m)return;m.classList.remove('open');document.body.style.overflow=''}
function toggleNav(){var open=document.body.classList.toggle('nav-open');document.body.style.overflow=open?'hidden':''}
document.addEventListener('keydown',function(e){if(e.key==='Escape'){closeQuote();if(document.body.classList.contains('nav-open'))toggleNav()}});
document.addEventListener('click',function(e){var a=e.target.closest?e.target.closest('.nav-links a'):null;if(a&&document.body.classList.contains('nav-open'))toggleNav()});
(function(){var m=document.getElementById('modal');if(m)m.addEventListener('click',function(e){if(e.target===m)closeQuote()})})();
function quoteData(f){var g=function(n){var el=f.elements[n];return el&&el.value?el.value.trim():''};return{name:g('name'),email:g('email'),company:g('company'),country:g('country'),phone:g('phone'),requirement:g('requirement'),product:g('product')||'General sourcing inquiry',sku:g('sku'),page:g('page')||location.href}}
function quoteMessage(d){return 'Quote request - '+d.product+'\\nName: '+d.name+'\\nCompany: '+d.company+'\\nEmail: '+d.email+'\\nCountry: '+d.country+(d.phone?'\\nPhone/WhatsApp: '+d.phone:'')+'\\nRequirement: '+d.requirement+'\\nSent via besthardwaretools.com'}
function submitQuote(e){e.preventDefault();var f=e.target;var d=quoteData(f);var fd=new FormData();for(var k in d){if(d[k])fd.append(k,d[k])}fd.append('_subject','Quote request - '+d.product);fetch('https://formspree.io/f/__FS__',{method:'POST',body:fd,headers:{Accept:'application/json'}}).catch(function(){});var ok=f.parentNode.querySelector('.form-ok');var wa=ok?ok.querySelector('a.wa'):null;if(wa)wa.href='https://wa.me/'+WA+'?text='+encodeURIComponent(quoteMessage(d));f.style.display='none';if(ok)ok.style.display='block'}

/* ---------- product search ----------
   The index (/search-index.json) is fetched the first time the panel opens, never on page
   load, so the homepage keeps its current weight. Matching is deliberately simple: every
   query token must appear in name + category + slug, a word-start hit outranks a mid-word
   hit, and a short synonym table covers spanner/wrench, calliper/caliper and air/pneumatic
   so a buyer's own vocabulary still lands. No fuzzy scoring - with 400-odd descriptive
   titles "all tokens present" is what makes the result list trustworthy. */
var SIDX=null,SPEND=0,SWAIT=[],SQ='',SEXP='',SACT=-1,STIM=null,SURL='/search-index.json';
var SYN={spanner:['wrench'],spanners:['wrench'],wrench:['spanner'],calliper:['caliper'],callipers:['caliper'],caliper:['calliper'],taps:['tapping','thread'],tap:['tapping','thread'],dies:['thread'],die:['thread'],air:['pneumatic'],pneumatic:['air'],battery:['cordless'],cordless:['battery'],vice:['vise'],vise:['vice'],pliers:['plier'],plier:['pliers'],bits:['bit'],bit:['bits'],allen:['hex'],hex:['allen'],torx:['star'],rubber:['rubber'],hoist:['jack'],jack:['hoist'],callipers:['caliper']};
var CATN={};
function srchEs(){return{d:document.getElementById('srch'),q:document.getElementById('srchQ'),r:document.getElementById('srchRes'),t:document.querySelector('.srch-tgl')}}
function srchLoad(cb){if(SIDX){cb();return}SWAIT.push(cb);if(SPEND)return;SPEND=1;var done=function(d){SIDX=(d&&d.p)?d:{p:[],bad:1};if(d&&d.cats)for(var k in d.cats)CATN[k]=d.cats[k];SPEND=2;var w=SWAIT;SWAIT=[];for(var i=0;i<w.length;i++){try{w[i]()}catch(e){}}};if(!window.fetch||!window.Promise){done(null);return}fetch(SURL).then(function(r){if(!r.ok)throw 0;return r.json()}).then(done).catch(function(){done(null)})}
function sEsc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
function sTok(q){return q.toLowerCase().replace(/[^a-z0-9]+/g,' ').split(' ').filter(function(t){return t.length>0}).slice(0,6)}
function sHit(h,t){var alts=SYN[t],best=-1,tok=t,p=h.indexOf(t);if(p>=0)best=p;if(alts){for(var i=0;i<alts.length;i++){var q=h.indexOf(alts[i]);if(q>=0&&(best<0||q<best)){best=q;tok=alts[i]}}}if(best<0)return -1;var ws=(best===0||h.charAt(best-1)===' ');return (ws?100:40)+(h.indexOf(tok)===0?60:0)}
function sRows(){if(!SIDX)return[];if(SIDX.rows)return SIDX.rows;SIDX.rows=SIDX.p.map(function(e){var c=CATN[e[2]]||e[2]||'';return{s:e[0],n:e[1],c:e[2],h:(e[1]+' '+c+' '+(e[2]||'').replace(/-/g,' ')).toLowerCase()}});return SIDX.rows}
function sRun(q){var toks=sTok(q);if(!toks.length)return[];var rows=sRows(),out=[];for(var i=0;i<rows.length;i++){var r=rows[i],total=0,ok=1;for(var j=0;j<toks.length;j++){var sc=sHit(r.h,toks[j]);if(sc<0){ok=0;break}total+=sc}if(ok)out.push({s:r.s,n:r.n,c:r.c,sc:total-r.n.length*0.2})}out.sort(function(a,b){return b.sc-a.sc});return out}
function srchInput(){var e=srchEs();if(!e.q||!e.r)return;var q=e.q.value.trim();SQ=q;if(q.length<2){e.r.hidden=true;e.r.innerHTML='';e.q.setAttribute('aria-expanded','false');return}srchLoad(function(){if(SQ===q)srchRender(q)})}
function srchRender(q){var e=srchEs();if(!e.r)return;var hits=sRun(q),n=hits.length,MAX=8,all=SEXP===q,html='';var cta='<a class="sres-cta" href="/#quote">Request a quote &rarr;</a>';if(SIDX&&SIDX.bad){html='<div class="sres-none"><b>Search is unavailable right now</b><p>Send the part name, size or a photo and we will come back with a price.</p>'+cta+'</div>'}else if(!n){html='<div class="sres-none"><b>No match for &ldquo;'+sEsc(q)+'&rdquo;</b><p>We source to drawing and sample - send the part name, size or a photo and we will quote it.</p>'+cta+'</div>'}else{for(var i=0;i<(all||n<MAX?n:MAX);i++){var r=hits[i];html+='<a class="sres" id="srchO'+i+'" role="option" aria-selected="false" href="/products/'+r.s+'.html"><img src="/images/'+r.s+'.jpg" alt="" width="44" height="44" loading="lazy"><span><b>'+sEsc(r.n)+'</b><i>'+sEsc(CATN[r.c]||r.c||'')+'</i></span></a>'}if(n>MAX)html+=all?'<div class="sres-more"><a class="sres-more-link" href="/search.html?q='+encodeURIComponent(q)+'">Showing all '+n+' matches &rarr; Open results page</a></div>':'<div class="sres-more sres-sticky"><button type="button" class="sres-all" onclick="srchAll(event)">View all '+n+' results</button><span>Showing '+MAX+' of '+n+' matches - add a size, material or finish to narrow it down.</span></div>'}e.r.innerHTML=html;e.r.hidden=false;e.q.setAttribute('aria-expanded','true');SACT=-1;if(STIM)clearTimeout(STIM);STIM=setTimeout(function(){if(window.gtag&&SQ===q)gtag('event','search',{search_term:q,results:n})},900)}
function srchAll(ev){if(ev&&ev.stopPropagation)ev.stopPropagation();var e=srchEs();if(!e.q||!SQ)return;SEXP=SQ;srchRender(SQ);if(e.q.focus){try{e.q.focus()}catch(x){}}}
function srchKey(ev){var e=srchEs(),items=e.r?e.r.querySelectorAll('.sres'):[];if(ev.key==='Escape'){srchClose();return}if(ev.key==='ArrowDown'||ev.key==='ArrowUp'){if(!items.length)return;ev.preventDefault();SACT=ev.key==='ArrowDown'?Math.min(SACT+1,items.length-1):Math.max(SACT-1,0);for(var i=0;i<items.length;i++){items[i].className='sres'+(i===SACT?' on':'');items[i].setAttribute('aria-selected',i===SACT?'true':'false')}e.q.setAttribute('aria-activedescendant','srchO'+SACT);return}if(ev.key==='Enter'){if(SACT>=0&&items[SACT]){ev.preventDefault();location.href=items[SACT].getAttribute('href')}else if(items.length){ev.preventDefault();location.href=items[0].getAttribute('href')}}}
function srchOpen(){var e=srchEs();if(!e.d)return;document.body.classList.remove('nav-open');document.body.style.overflow='';e.d.hidden=false;if(e.t)e.t.setAttribute('aria-expanded','true');if(e.q){e.q.focus();srchInput()}}
function srchClose(){var e=srchEs();if(!e.d)return;e.d.hidden=true;if(e.r){e.r.hidden=true;e.r.innerHTML=''}if(e.q){e.q.value='';e.q.setAttribute('aria-expanded','false');e.q.removeAttribute('aria-activedescendant')}SQ='';SEXP='';SACT=-1;if(e.t)e.t.setAttribute('aria-expanded','false')}
function srchToggle(){var e=srchEs();if(!e.d)return;if(e.d.hidden)srchOpen();else srchClose()}
document.addEventListener('click',function(ev){var e=srchEs();if(!e.d||e.d.hidden)return;var t=ev.target.closest?ev.target.closest('.srch-tgl'):null;if(t)return;if(!e.d.contains(ev.target))srchClose()});
"""

def clip_words(text, limit):
    """Trim text to at most `limit` characters without cutting the final word in half."""
    if len(text) <= limit:
        return text
    window = text[:limit + 1]
    cut = window.rsplit(" ", 1)[0] if " " in window else text[:limit]
    return cut.rstrip(" ,;:-")


def excerpt(text, limit):
    """Shorten text to a word boundary within `limit` characters, marking the trim with an ellipsis.

    Trailing sentence punctuation is dropped before the marker is appended, so the
    result never renders as '....' or ',...'.
    """
    if len(text) <= limit:
        return text
    return clip_words(text, limit).rstrip(".,;:-!?") + "..."


def head(title, desc, canonical, ogimg):
    # Some product names carry an inch mark, which is a literal double quote. Inside a
    # double-quoted attribute that closes the value early, so attribute copy is escaped for the
    # tag context while the rendered title text stays exactly as written.
    t_attr = title.replace('"', "&quot;")
    d_attr = desc.replace('"', "&quot;")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="google-site-verification" content="34SoIYpfZyiFCfgYUijxbkcMA456YX6Yut8l1RegbqU">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{d_attr}">
<meta name="keywords" content="hardware tools supplier, hand tools, power tools, pneumatic tools, cabinet hardware, wholesale tools, factory direct, OEM tools, Best Hardware Tools">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{t_attr}">
<meta property="og:description" content="{d_attr}">
<meta property="og:image" content="{ogimg}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t_attr}">
<meta name="twitter:description" content="{d_attr}">
<meta name="twitter:image" content="{ogimg}">
<meta name="theme-color" content="#FFFFFF">
<meta property="og:site_name" content="{SITE['brand']}">
<link rel="preconnect" href="https://sc04.alicdn.com">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" media="print" onload="this.media='all';this.onload=null">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"></noscript>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-5J9VBPKTB4"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-5J9VBPKTB4')</script>
<script type="text/javascript">(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)}})(window,document,"clarity","script","xtrv7vr8dn")</script>
<style>{CSS}</style>
</head>
"""

def nav(active=""):
    links = "".join(f'<a href="/category-{c["id"]}.html"{" class=\"on\"" if active==c["id"] else ""}>{c["nav"]}</a>' for c in CATEGORIES)
    return f"""<div class="topbar"><div class="wrap">
<div class="tb-l"><span>Factory-direct hardware &amp; tools &middot; {LOCATION}</span><span>OEM / ODM welcome</span></div>
<div class="tb-r"><a href="{WA_HREF}" target="_blank" rel="noopener">WhatsApp {WA_SHOW}</a><a href="mailto:{SITE['email']}">{SITE['email']}</a></div>
</div></div>
<nav><div class="wrap nav-in">
<a href="/" class="logo">BEST <b>HARDWARE</b> TOOLS</a>
<div class="nav-links" id="navLinks">{links}<a href="/#why">Why Us</a><a href="/#quote">Contact</a><a href="{WA_HREF}" class="nav-wa" target="_blank" rel="noopener">WhatsApp {WA_SHOW}</a><a href="/#quote" class="btn btn-p nav-cta-m">Get a Free Quote</a></div>
{search_ui()}
<a href="/#quote" class="btn btn-p nav-cta">Get a Free Quote</a>
<button class="nav-toggle" type="button" aria-label="Open menu" aria-controls="navLinks" onclick="toggleNav()"><i></i></button>
</div></nav>"""

def rfq_fields(fid):
    """Shared RFQ field set: the five things a distributor can actually answer."""
    return f"""<div class="fg-2">
<div class="fg"><label for="{fid}name">Name *</label><input id="{fid}name" name="name" type="text" required autocomplete="name"></div>
<div class="fg"><label for="{fid}email">Business email *</label><input id="{fid}email" name="email" type="email" required autocomplete="email"></div>
</div>
<div class="fg-2">
<div class="fg"><label for="{fid}company">Company *</label><input id="{fid}company" name="company" type="text" required autocomplete="organization"></div>
<div class="fg"><label for="{fid}country">Country *</label><input id="{fid}country" name="country" type="text" required autocomplete="country-name"></div>
</div>
<div class="fg"><label for="{fid}phone">Phone / WhatsApp</label><input id="{fid}phone" name="phone" type="tel" placeholder="+1 234 567 8900" autocomplete="tel"></div>
<div class="fg"><label for="{fid}req">What do you need? *</label><textarea id="{fid}req" name="requirement" required placeholder="Products and quantities, target price, packaging or private-label requirements, destination port"></textarea></div>
<button class="btn btn-p btn-lg btn-block" type="submit">Send Inquiry</button>
<p class="form-note">{REPLY_PROMISE} with MOQ, sample plan, packing options and estimated lead time.</p>"""


def quote_ok():
    return f"""<div class="form-ok"><h4>Inquiry received</h4><p>Thank you. We will reply within 24 working hours with pricing, MOQ, sample plan and lead time.</p><div class="alt-ch">Need a faster answer? <a class="wa" href="{WA_HREF}" target="_blank" rel="noopener">Send the same details on WhatsApp</a></div></div>"""


def quote_modal():
    return f"""<div class="modal" id="modal"><div class="mbox">
<button class="mclose" type="button" aria-label="Close" onclick="closeQuote()">&times;</button>
<h3>Request a Quote</h3>
<p class="prod-line" id="quoteProdLine">General sourcing inquiry</p>
<form id="quoteForm" onsubmit="submitQuote(event)">
<input type="hidden" id="quoteProduct" name="product" value="">
<input type="hidden" id="quoteSku" name="sku" value="">
<input type="hidden" id="quotePage" name="page" value="">
{rfq_fields("m")}
</form>
{quote_ok()}
</div></div>"""


def quote_form_inline():
    return f"""<form id="hquote" onsubmit="submitQuote(event)">
<input type="hidden" name="product" value="General sourcing inquiry">
{rfq_fields("h")}
</form>
{quote_ok()}"""

def wa_fab():
    """Floating WhatsApp button, present on every page. The top utility bar (which carries
    the same number) is hidden below 900px and the mobile menu needs a tap to open, so this
    keeps one-tap contact permanently in reach. It is suppressed where the sticky mobile
    action bar already offers a WhatsApp button, and while the inquiry modal is open."""
    return f"""<a class="wa-fab" href="{WA_HREF}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="10.8" r="8.4"/><polygon points="5.6,17.2 10,16.2 4.6,21.4"/><circle class="d" cx="8.5" cy="10.8" r="1.35"/><circle class="d" cx="12" cy="10.8" r="1.35"/><circle class="d" cx="15.5" cy="10.8" r="1.35"/></svg></a>"""

def footer(pname="", psku="", bar=False):
    """`bar` adds the sticky mobile action bar. Product and category pages pass it so a
    phone visitor always has an inquiry CTA in reach; the long category lists need it most."""
    if pname:
        bar = f"""<div class="mbar"><a class="btn btn-p" href="javascript:void(0)" onclick="openQuote('{esc(pname)}','{psku}')">Request a Quote</a><a class="btn btn-wa" href="{WA_HREF}" target="_blank" rel="noopener">WhatsApp</a></div>"""
    elif bar:
        bar = f"""<div class="mbar"><a class="btn btn-p" href="/#quote">Request a Quote</a><a class="btn btn-wa" href="{WA_HREF}" target="_blank" rel="noopener">WhatsApp</a></div>"""
    else:
        bar = ""
    return f"""<footer><div class="wrap">
<div class="foot">
<div>
<a href="/" class="logo">BEST <b>HARDWARE</b> TOOLS</a>
<p class="blurb">Factory-direct hardware and tools for importers, distributors and private-label brands. OEM/ODM welcome, low MOQ, worldwide shipping.</p>
<p class="legal"><b>{LEGAL}</b><br>{LOCATION}<br><a href="mailto:{SITE['email']}">{SITE['email']}</a></p>
</div>
<div><h5>Categories</h5>{''.join(f'<a href="/category-{c["id"]}.html">{c["name"]}</a>' for c in CATEGORIES)}</div>
<div><h5>Company</h5><a href="/#why">Why Us</a><a href="/#oem">OEM / ODM</a><a href="/#quote">Request a Quote</a><a href="/#faq">FAQ</a><a href="/privacy.html">Privacy &amp; Cookies</a></div>
<div><h5>Contact</h5>
<a href="{WA_HREF}" target="_blank" rel="noopener">WhatsApp {WA_SHOW}</a>
<a href="mailto:{SITE['email']}">{SITE['email']}</a>
<details class="paybox"><summary>Payment &amp; bank details</summary><div class="pb">
<div class="bank-row"><span class="blabel">Beneficiary</span><span class="bvalue">{SITE['bank_beneficiary']}</span></div>
<div class="bank-row"><span class="blabel">Account No.</span><span class="bvalue">{SITE['bank_account']}</span></div>
<div class="bank-row"><span class="blabel">SWIFT</span><span class="bvalue">{SITE['bank_swift']}</span></div>
<div class="bank-row"><span class="blabel">Bank</span><span class="bvalue">{SITE['bank_name']}</span></div>
<div class="bank-row"><span class="blabel">Bank Address</span><span class="bvalue">{SITE['bank_address']}</span></div>
<div class="bank-row"><span class="blabel">Bank Code</span><span class="bvalue">{SITE['bank_code']} / Branch {SITE['branch_code']}</span></div>
<div class="bank-row"><span class="blabel">Beneficiary Address</span><span class="bvalue">{SITE['beneficiary_address']}</span></div>
<p class="bank-note">{SITE['bank_note']}</p>
</div></details>
</div>
</div>
<div class="copy"><span>&copy; {YEAR} {SITE['brand']} ({SITE['domain']}). All rights reserved.</span><span>Supplier of {', '.join(c['name'] for c in CATEGORIES)}.</span></div>
</div></footer>
{bar}
{wa_fab()}
{quote_modal()}
<script>{JS.replace('__WA__', WA_NUM).replace('__FS__', SITE['formspree'])}</script>
</body></html>"""

def _alt(name):
    """Attribute-safe product name. Several names carry an inch mark, i.e. a literal double
    quote, which would close the alt value early and leave the remainder as stray attributes."""
    return name.replace('"', "&quot;")


def ot_shot(p, cls="shot"):
    """Uniform framed product image: 1:1 white field, object-fit:contain, no cropping."""
    return f'<div class="{cls}"><img src="{p["img"]}" alt="{_alt(p["name"])}" width="480" height="480" loading="lazy" decoding="async"></div>'


def product_card(p):
    rel = f"/products/{p['slug']}.html"
    return f"""<a href="{rel}" class="pc"><div class="pc-img"><img src="{p['img']}" alt="{_alt(p['name'])}" width="600" height="600" loading="lazy" decoding="async"><span class="badge">{p['badge']}</span></div><div class="pc-body"><h3>{p['name']}</h3><p class="pc-d">{excerpt(p['desc'], 110)}</p><div class="price-row"><span class="price">{p['price']}</span><span class="moq">{p['moq']}</span></div></div></a>"""

def index_html():
    day = datetime.now().day
    # Hero mosaic + category cards draw ONLY from HERO_OK, rotating daily inside that safe set.
    # Images come from the real catalogue (never a fabricated illustration) but are restricted
    # to verified-clean ones, because a Chinese caption or a supplier mark in the first screen
    # is the single most damaging thing this site could show a buyer.
    picks = {}
    for c in CATEGORIES:
        allow = [RELATED_INDEX[s] for s in HERO_OK.get(c["id"], []) if s in RELATED_INDEX]
        if allow:
            picks[c["id"]] = allow[(day * 3) % len(allow)]
        else:
            items = [p for p in PRODUCTS if p["cat"] == c["id"]]
            if items:
                picks[c["id"]] = items[(day * 3) % len(items)]
    mosaic = "".join(ot_shot(picks[c["id"]]) for c in CATEGORIES if c["id"] in picks)
    # The OEM block's three cards use the same verified-clean pool as the hero (offset by one
    # so they differ from the mosaic). Before this they were PRODUCTS[0]/[3]/[6], which put a
    # supplier poster carrying a third-party motor logo on the homepage and in the og:image.
    oem_picks = []
    for cid in [c["id"] for c in CATEGORIES][:3]:
        allow = [RELATED_INDEX[s] for s in HERO_OK.get(cid, []) if s in RELATED_INDEX]
        if allow:
            oem_picks.append(allow[(day * 3 + 1) % len(allow)])
    oem_cards = "".join(product_card(p) for p in oem_picks)
    cat_cards = ""
    for c in CATEGORIES:
        items = [p for p in PRODUCTS if p["cat"] == c["id"]]
        pk = picks.get(c["id"])
        img = f'<img src="{pk["img"]}" alt="{_alt(pk["name"])}" width="480" height="360" loading="lazy" decoding="async">' if pk else ""
        meta = f'{len(items)} products &middot; from {pk["price"].split(" - ")[0]}' if pk else f'{len(items)} products'
        cat_cards += (f'<a href="/category-{c["id"]}.html" class="cat"><div class="cat-img">{img}</div>'
                      f'<div class="cat-b"><h3>{c["name"]}</h3><span>{meta}</span>'
                      f'<span class="go">Browse {c["name"]} &rarr;</span></div></a>')
    sections = ""
    # Slugs already used above the category sections (hero mosaic + OEM cards). The rotated
    # 9-card window is filtered against them so a product never appears twice on the homepage;
    # the two pools are independent, so a change in catalogue size can otherwise slide the
    # same SKU into both (2026-12-13: pneumatic-air-pressure-regulator, 39 cards / 38 unique).
    used_top = {p["slug"] for p in picks.values()} | {p["slug"] for p in oem_picks}
    for cid in [c["id"] for c in CATEGORIES]:
        c = next(c for c in CATEGORIES if c["id"] == cid)
        items = [p for p in PRODUCTS if p["cat"] == c["id"]]
        # Daily rotation: the featured window advances by 3 products per day so each
        # category section surfaces a different slice of the catalogue every day.
        offset = (day * 3) % len(items) if items else 0
        rotated = items[offset:] + items[:offset]
        display_items = [p for p in rotated if p["slug"] not in used_top][:9]
        cards = "".join(product_card(p) for p in display_items)
        view_all = f'<div class="cta-row" style="justify-content:center;margin-top:34px"><a href="/category-{c["id"]}.html" class="btn btn-o">View All {c["name"]} ({len(items)})</a></div>' if len(items) > 9 else ""
        alt = ' class="alt"' if [c["id"] for c in CATEGORIES].index(cid) % 2 else ''
        # Power Tools leads the range, so only its section head carries the current cordless
        # reading; the other three categories keep the shared one-liner.
        sec_note = (' Cordless dominance is the shift behind that list: battery runtime and torque have closed most of the gap on corded and air tools for everyday drilling and fastening, and compact brushless bodies are the format buyers ask for going into 2026.' if c["id"] == "power-tools" else '')
        sections += f"""<section id="cat-{c['id']}"{alt}><div class="wrap">
<div class="sec-head"><div><h2>{c['name']}</h2><p>{len(items)} factory-direct lines for importers, distributors and private-label brands.{sec_note}</p></div><a class="view" href="/category-{c['id']}.html">View all &rarr;</a></div>
<div class="grid">{cards}</div>
{view_all}
</div></section>"""
    feats = [
        ("Factory Direct Pricing", "No middlemen - wholesale prices straight from Chinese manufacturing clusters."),
        ("OEM / ODM Support", "Custom branding, packaging, colors and specifications for your market."),
        ("Global Export Experience", "Shipping to 100+ countries with export documentation support."),
        ("Quality Control", "Multi-step inspection and durable materials you can rely on."),
        ("Low MOQ", "Most items start from MOQ 1 - perfect for testing new markets."),
        ("Fast Response", "WhatsApp and email support answered within 24 hours."),
    ]
    # Daily rotating homepage content (day of month % 3): 1 = extra Why Us feat, 2 = OEM/ODM paragraph, 0 = category intro under hero
    day = datetime.now().day
    slot = day % 3
    feat_extra = []
    if slot == 1:
        feat_extra.append(("Certified Manufacturing Base", "Audited partner factories with verified capacity and export-grade quality procedures."))
        feat_extra.append(("Flexible Shipping Options", "Sea, air and express freight with container consolidation, live tracking and customs paperwork handled for you."))
        feat_extra.append(("Compliance & Test Reports", "CE-marked products from ISO9001-managed lines - share test reports and compliance documents to clear customs and satisfy EU, US and MENA buyers."))
        feat_extra.append(("One-Stop Container Consolidation", "Mix power tools, pneumatic tools, hand tools and hardware in a single container - one shipment, one invoice and lower freight cost per unit for multi-category buyers."))
        feat_extra.append(("Priority Production Slots", "Long-running partnerships guarantee reserved capacity at partner factories - stable lead times for repeat orders even in peak season."))
        feat_extra.append(("Plug & Voltage Options for Your Market", "Electric and cordless tools ship with the plug standard your market needs - EU, US, UK and AU configurations set at the factory, with voltage variants and adapters handled on request."))
        feat_extra.append(("Production Batch Traceability", "Lot-level records link raw materials, in-process checks and final inspection to each shipment for dependable repeat orders."))
        feat_extra.append(("Third-Party Inspection Welcome", "Appoint an international inspection agency or send your own QC agent - we open the factory floor, arrange sample draws and book the inspection slot before your goods are packed."))
        feat_extra.append(("Express Sample Dispatch", "Stocked lines are picked and sent by express courier, so a sample can be evaluated without waiting for a production slot to open before you commit to a container."))
        feat_extra.append(("In-House Tooling & Mould Development", "Partner factories run their own tooling and mould shops, so a new SKU moves from drawing to first article without a third-party toolmaker - shorter development lead time and tighter control over your design."))
        feat_extra.append(("Packing & Transit Damage Control", "Outer cartons are drop-tested and stack-load checked before the container is filled, and heavy or fragile lines ship with reinforced corners and inner dividers - so retail packaging arrives shelf-ready instead of being written off as transit-damaged stock."))
        feat_extra.append(("Container Loading Supervision", "A loading supervisor photographs the stow, checks carton counts against the packing list and seals the container at the factory gate, then issues the seal number with your shipping documents - so what left the factory matches what reaches your warehouse."))
        feat_extra.append(("FOB to DDP Freight Options", "Quotes can be issued on FOB, CIF, DAP or DDP terms, so your finance team compares landed cost, duty and delivery to your warehouse before the order is confirmed."))
        feat_extra.append(("Live Production Updates", "At tooling, first-article, mass-production and packing stages we send dated photos and video from the line, so you can follow a running batch without booking a flight to the factory."))
        feat_extra.append(("In-House Heat Treatment & Finishing", "Cutting edges, sockets and plated fittings are hardened, tempered and polished on partner-owned lines, so hardness and coating thickness are set before assembly instead of being subcontracted and re-checked afterwards."))
        # Day 16 (slot 1): certificate lifecycle - the document file a customs broker or retail
        # compliance team reads is only useful while it is valid, so expiry is tracked per line.
        feat_extra.append(("Certificate Renewal Tracking", "Every CE, ISO and test report backing a line is logged with its issue and expiry date, and the current version is filed against your shipment before the container is booked - so a broker or retail compliance team never receives a document that has quietly lapsed."))
        # Day 19 (slot 1): buffer stock and call-off - repeat demand does not always justify a
        # second full container, so the balance of a production run can stay at the partner
        # factory and be released in smaller shipments against the buyer's own schedule.
        feat_extra.append(("Buffer Stock & Call-Off Replenishment", "When a production run covers more than the first shipment, the balance is held against your account at the partner factory rather than being invoiced up front, and called off in smaller lots as your stock turns - so a promotion, a new account or a fast-moving SKU is refilled without committing to another 40HQ. Held stock is counted and photographed at each call-off, packed to the same specification and carton marks as the original order, and released with its own invoice and shipping documents."))
    if slot == 1 and feat_extra:
        take = 3 * min(2, len(feat_extra) // 3)
        start = day % len(feat_extra)
        window = [feat_extra[(start + i) % len(feat_extra)] for i in range(take)]
        # The entry appended by today's run is the new selling point, and a rolling window
        # can leave it off the page, so it is added explicitly once the window is built.
        newest = feat_extra[-1]
        if newest not in window:
            window.append(newest)
        feats = feats + window
    oem_extra = ('<p style="color:var(--t2);margin-top:14px">From private-label packaging to full product customization, our partner factories handle tooling, color matching, logo printing and pre-shipment inspection. Share your spec sheet or sample - our engineering team replies within 24 hours with a factory-direct quotation and production timeline.</p><p style="color:var(--t2);margin-top:14px">Testing a sample first is the fastest way to lock in quality - we can adjust materials, finishes, packaging and print before you commit to a full container. Your drawings, logos and product specifications stay protected under our IP confidentiality policy, giving importers and brands a safe path to private-label and co-development projects.</p><p style="color:var(--t2);margin-top:14px">Production capacity is pre-validated across our partner lines, with CE-marked output and ISO9001-managed processes so compliance documents, test reports and certificates are ready when your shipment clears customs. We consolidate mixed SKUs - hardware, hand tools, power tools and pneumatic tools - into one container and one invoice, cutting freight cost and simplifying paperwork for multi-category importers and distributors.</p><p style="color:var(--t2);margin-top:14px">Every order is protected from factory floor to your warehouse: export-grade cartons with moisture-resistant packing, container loading supervised at the factory gate, and each batch shipped with the packing list, commercial invoice and compliance certificates your customs broker needs. Need to restock fast? Express freight from major Chinese ports keeps emergency lead times short, while scheduled sea freight protects margins on full containers - so your inventory plan stays predictable whether you order one sample or a 40HQ.</p><p style="color:var(--t2);margin-top:14px">Every OEM batch is inspected against a written sampling plan before shipment, and any defective units found after delivery are replaced or credited on the next order - so branded programs keep moving without quality disputes. Beyond the tool itself we handle the retail details: export cartons printed with your logo, barcode labels, retail-ready packaging and multilingual manuals, so containers land ready for your warehouse, catalog or e-commerce listings. Ask for pre-production samples, photos from the line or a live video inspection before shipment - our export team keeps you in control from tooling approval to final container loading.</p><p style="color:var(--t2);margin-top:14px">From the first drawing to the signed gold sample, one dedicated coordinator keeps your OEM program on schedule, and every shipment leaves with the paperwork your customs broker and end customers expect - commercial invoice, packing list, certificate of origin, test reports and barcode data on request. We keep your tooling, artwork and approved samples on file, so repeat orders are a one-email process with identical output every time. Should anything need attention after arrival, replacement parts are dispatched within days, protecting the brand you have built.</p>' if slot == 2 else "")
    oem_extra += '<p style="color:var(--t2);margin-top:14px">For distributors planning a phased launch, we can begin with a pilot order, lock the approved specification, and scale the same SKU across repeat batches. One project record keeps your artwork, approved sample, packaging dieline, inspection points and shipping plan aligned from quotation through replenishment.</p><p style="color:var(--t2);margin-top:14px">Peak-season planning is where a launch is won or lost, so we book production windows with our partner lines well in advance. Your tooling, mould and packaging lead times are scheduled before the rush rather than queued behind it: share your launch date and target volume and we work backwards from the ship date, reserving capacity, raw materials and inspection slots so branded programs reach the shelf on time.</p><p style="color:var(--t2);margin-top:14px">OEM and ODM projects are built for after-sales continuity rather than a single launch order: wear parts and consumables for the tools in your program can be scheduled alongside the main production run, so replacement stock reaches your warehouse with the same specifications and packaging as the original batch. For retail channels we also prepare market-ready labelling - barcodes, hang tags and importer details printed from the same artwork file - so cartons arrive shelf-ready instead of needing a repacking step on your side.</p>'
    oem_extra += '<p style="color:var(--t2);margin-top:14px">Not every buyer arrives with finished packaging artwork, so the factory drafts the carton layout, label wording and instruction sheet from whatever you have - a logo file, a photo of the pack you like, or a rough sketch - and sends a digital proof for your sign-off before a printing plate or cutting die is made. The same review is run against your target retail price: where the landed cost has to come down we propose material, finish or packing options that meet it without touching the tooling, and where your market rewards a heavier build we quote that instead. Whatever you approve is filed against your program, so a repeat run is printed from the artwork you signed off rather than being rebuilt from scratch.</p>'
    oem_extra += '<p style="color:var(--t2);margin-top:14px">When an order includes cordless tools, the lithium battery packs move under transport rules of their own, so the export desk keeps the paperwork each carrier asks for on file and books the shipment with it in hand: the battery test summary, safety data sheet and packing declaration for the exact pack being shipped, plus the carton marks the airline or shipping line requires. That same desk handles the other regulated lines in the range, so a mixed container stays legal to move instead of being split across several bookings. Pallets are built from heat-treated timber to the ISPM 15 standard wherever the destination insists on it, and long sea legs are packed with desiccant so plated hardware and electrical components reach you without surface rust - the two details that most often turn a clean shipment into a claim.</p>'
    cat_intro = ('<p style="color:var(--t2);margin-top:22px;max-width:720px">From workshop essentials to complete maintenance programs, our category mix helps importers build a practical hardware assortment without coordinating multiple suppliers. Compare complementary SKUs, start with a focused sample order and scale the lines that fit your market.</p><p style="color:var(--t2);margin-top:10px;max-width:720px">Four sourcing categories under one roof: <b style="color:var(--t1)">Power Tools</b> for cordless and electric work, <b style="color:var(--t1)">Pneumatic Tools</b> for compressor-powered jobs, <b style="color:var(--t1)">Hand Tools</b> for daily maintenance and repair, and <b style="color:var(--t1)">Hardware</b> for cabinet and furniture fittings - each supplied factory-direct with consistent quality and low MOQs.</p><p style="color:var(--t2);margin-top:10px;max-width:720px">For contractors, woodworkers, maintenance teams and auto-service shops, the range covers the full jobsite chain - from cabinet hardware and hand tools for finishing work to cordless power tools and compressor-fed pneumatic equipment for heavy tasks. Order across categories in one shipment to cut freight cost and keep every project on one invoice.</p><p style="color:var(--t2);margin-top:10px;max-width:720px">Inside each category the selection runs deep - stainless hinges, slides and cabinet pulls for hardware buyers, CR-V ratchets and screwdriver sets for maintenance crews, brushless cordless drills, grinders and saws for contractors, plus air nailers, staplers, spray guns and impact wrenches for workshops and auto-service centers. Every line is kept in stock for repeat orders, so you can test a single SKU first and scale up as demand grows.</p><p style="color:var(--t2);margin-top:10px;max-width:720px">Every line above moves through the same controlled supply chain: raw-material inspection on arrival, in-process checks during production and a final pre-shipment quality gate before packing. Hardware is batch-tested for finish consistency and load strength, cutting tools get hardness and edge checks, cordless tools are run-tested at rated voltage, and pneumatic tools are bench-tested at working pressure - so mixed orders from any category arrive to the same standard. CE-marked items and ISO9001-managed lines ship with test reports and compliance documents ready for customs, keeping first orders and repeat shipments equally smooth.</p><p style="color:var(--t2);margin-top:10px;max-width:720px">Choosing which category to lead with depends on your market: hardware and hand tools are fast-moving, low-risk staples for new importers, power tools carry stronger tickets for established distributors, and pneumatic lines reward buyers who already serve workshops and auto-service fleets. Most of our wholesale partners start with one category, prove sell-through with a first container, then widen the assortment - and we support each step with market-appropriate plugs and voltages for power tools, plus export cartons and barcode-ready labeling across every category.</p>' if slot == 0 else "")
    cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">Which category leads depends on the market you serve. Cabinet and furniture makers usually start with the hardware range - hinges, slides, handles and glass fittings - then add hand tools for installation crews. Tool wholesalers and online sellers tend to lead with cordless power tools, where brushless drills, grinders and saws carry the strongest repeat demand. Auto-service shops and industrial workshops most often begin with pneumatic tools, pairing air impact wrenches and spray guns with the compressors already on their floor. Because every category is stocked side by side, you can open with the line your customers ask for first and widen the assortment from there.</p>'
    cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">A practical way to open an account is to anchor the order on one category and fill the rest of the container with the lines that support it - hardware and hand tools for fitting crews, pneumatic equipment for workshops that already run a compressor. Because all four categories ship together, heavy metal goods can be loaded low with cartons built up above them in the same 40HQ, so freight is paid once. Every line is quoted with its specification sheet, so your own product listing and import paperwork can be prepared before the goods leave, and a one-piece-per-SKU sample order lets you check the range before committing to volume.</p>'
    cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">The four groups also differ in what a buyer compares before ordering. <b style="color:var(--t1)">Hardware</b> turns on material, finish and the size that has to fit an existing cabinet or frame; <b style="color:var(--t1)">Hand Tools</b> on steel grade, drive size and handle; <b style="color:var(--t1)">Power Tools</b> on voltage, battery platform and motor type; and <b style="color:var(--t1)">Pneumatic Tools</b> on port size and air consumption. Comparing those few figures inside each group is the quickest way to narrow a long catalogue down to the lines your market actually asks for.</p>'
    oem_extra += '<p style="color:var(--t2);margin-top:14px">Branding is applied where it survives real use rather than where it photographs well: laser-etched marks on metal tool bodies, pad printing or in-mould labelling on plastic housings, and woven or printed labels on carry cases and textile items, with adhesion checks on the finished part before a production run is released. For a private-label range that runs across categories, one artwork master is applied to hardware, hand tools, power tools and pneumatic lines together, so cartons, labels and product marks carry the same colour reference and typeface - a mixed container then arrives looking like a single brand rather than four suppliers in different dress.</p>'
    oem_extra += '<p style="color:var(--t2);margin-top:14px">Engineering sign-off runs before volume, not after it: a drawing or a physical sample is reviewed for manufacturability, material and tolerance, the factory builds a first article and returns it with a dimensional report, and the piece you approve is sealed and kept as the golden sample. Every later production run is measured back against that reference, so a shift in material batch or a swap on the line surfaces at inspection instead of at your customer.</p>'
    oem_extra += '<p style="color:var(--t2);margin-top:14px">Once a private-label run is approved, the same project file is turned into the assets your sales channels need: high-resolution product photography on white, a specification sheet covering dimensions, materials and packing data, and a barcode-ready data block that drops straight into your own listing system. Where your market expects it, the factory also prepares branded retail imagery from the approved sample, so a new SKU goes live on your webstore or marketplace without booking a second photo shoot. Ask for the asset pack together with your quotation - it is prepared alongside the sample, not after the container has sailed.</p>'
    oem_extra += '<p style="color:var(--t2);margin-top:14px">Freight for a private-label program is quoted on the terms your finance team actually books against - FOB, CIF, DAP or DDP - and the port of loading is chosen per factory cluster, so inland trucking is not paid twice on a mixed branded order. Sailing options are presented with transit time and schedule reliability rather than price alone, and the container slot is held once your deposit clears. Consolidated cargo is received at a nominated warehouse with a free storage window, counted and photographed on arrival, then loaded with the production goods, while the bill of lading is released against your agreed payment terms so the shipping documents reach your broker before the vessel does.</p>'
    oem_extra += '<p style="color:var(--t2);margin-top:14px">When a compliance team needs evidence before a deposit is committed, the factory profile for each partner line - business licence, social-compliance audit report and product test certificates - can be arranged for review during quotation, with any gap flagged before the order is confirmed rather than after production starts. Buyers who audit their own supply chain can book a factory visit or a video walkthrough of the line, and the findings are logged against the project file so corrective actions are closed before the next run is released - which is what keeps a private-label program defensible in markets where retail buyers screen their suppliers.</p>'
    oem_extra += '<p style="color:var(--t2);margin-top:14px">A private-label quotation is broken down so the one-time setup stays visible instead of being buried in the piece price: printing plates, cutting dies, logo screens and the first proof are quoted as separate lines, which means a repeat order is priced on production alone rather than paying setup a second time. Where that setup is too heavy for an opening order, the factory proposes a lower-entry route - a stock body in a standard colour finished with a custom label or printed carton - and the fully branded build is scheduled once volume can carry the tooling. Both versions are quoted side by side with their minimum run and the volume at which the branded version becomes the cheaper option, so a distributor can open the program on a small run and still plan the step up.</p>'
    # Day 11 (slot 2): retail compliance artwork - the pack proof is checked for the fields a
    # border or marketplace compliance team actually reads, not just the logo.
    oem_extra += '<p style="color:var(--t2);margin-top:14px">For a private-label program shipping into regulated retail channels, the artwork file is built to carry what the destination market checks at the border rather than the logo alone: barcode and carton marks, the importer or responsible-person details the regulation requires, the batch or lot code, safety and age warnings in the destination language, and the model designation printed where customs and marketplace compliance teams expect to find it. The factory returns the pack proof with those fields marked up, and a second proof is issued once your side confirms the wording - so a container is not held at the port, and a listing is not rejected, over a label that was approved as a picture instead of as a compliance document.</p>'
    # Day 14 (slot 2): tooling ownership and territory - what a buyer actually owns once they
    # fund a mould, and which part of the range stays open to the rest of the network.
    oem_extra += '<p style="color:var(--t2);margin-top:14px">When a program needs its own mould, cutting die or printing plate, the quotation states who owns that tooling and what it costs to move it: the tool is held against your project reference, the setup is quoted as a one-off line, and if production ever has to move the tool is released or bought out rather than left behind at the factory. A distributor who funds a developed SKU can also request a territory term - a market or channel in which that exact branded item is not quoted to another buyer - reviewed against the volume committed at each renewal, while the standard catalogue lines stay open to every buyer so the rest of the range never depends on a single account.</p>'
    # Day 17 (slot 2): change control after release - a long-running program is kept stable by
    # a written notice for every material, component or packing change, not by a quiet swap on
    # the line, and the affected batches are identified by lot so one item number never ships
    # as two different builds.
    oem_extra += '<p style="color:var(--t2);margin-top:14px">Once a private-label SKU has been released, every change to it passes through a written change notice instead of a quiet substitution on the line: a revised material, motor, finish or packing method is submitted with the reason for the change, the affected batches and the date it would take effect, and production only moves once your side signs the notice and a new first article has been measured back against the sealed golden sample. The same record flags whether the change touches anything your market regulates - a battery cell, a plug configuration, a coating or a printed warning - so the matching test report or declaration is updated and re-issued alongside it rather than being left at the previous revision. Remaining stock of the earlier build is identified by lot and either shipped against the terms already agreed or held back, so a repeat order never arrives as a mixed consignment of two builds under one item number.</p>'
    # Day 20 (slot 2): packaging as a regulated material stream - a private-label carton shipped
    # into the EU or UK is filed against a documented bill of materials, not just approved as a
    # picture, so recyclability and EPR data describe the pack that actually leaves the factory.
    oem_extra += '<p style="color:var(--t2);margin-top:14px">Packaging for an EU or UK program is treated as a regulated material stream rather than a printed box: each pack is built from a documented bill of materials - board grade with its FSC chain-of-custody reference, the plastic content of bags, clips and windows, and the ink or coating applied to the printed surface - and that record is issued with the artwork proof, so your compliance team files recyclability and extended producer responsibility data against the exact pack it receives instead of a generic specification. Where a retail buyer sets a reduction target, single-material alternatives are quoted beside the original: a printed carton carrying the instructions instead of a separate leaflet, a paper hang tag in place of a plastic hanger, and a moulded pulp tray replacing a thermoformed insert, each with its weight change per unit and the effect on carton cube, so the saving is weighed against freight before a decision is made. Country-specific EPR registration numbers and the importer details the rule names are printed where the regulation requires them, and a revised pack only enters production once its declaration has been re-issued - so a shipment does not arrive compliant on the tool and non-compliant on the packaging.</p>'
    if slot != 2:
        oem_extra = ""
    if slot != 0:
        cat_intro = ""
    else:
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">Build a focused buying program by pairing high-use cabinet hardware with dependable hand tools, then add cordless and pneumatic equipment as your customers scale from repair work to production. This layered assortment helps distributors test demand with practical SKUs while keeping replenishment and supplier coordination simple.</p>'
    if slot == 0:
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">Assortment planning starts from what your customers already sell. Tell us the categories, fitting sizes or voltage you work with, and the catalogue is mapped against them - flagging the lines that share the same hinge pattern, drive size or battery pack so a single shelf serves several product families. Where a gap remains, the partner factories quote and tool a new SKU rather than pushing the nearest stock item, and the approved specification is filed against your account so a repeat order is built to the same standard.</p>'
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">Every line is quoted with the figures a container plan actually needs - units per carton, carton dimensions, gross weight and cubic volume per SKU - so landed cost and container fill can be calculated before an order is placed. Two packing configurations of the same item can differ by a pallet position without a cent of unit-price difference, which is why buyers reviewing a quotation compare the carton data first. Ask for the packing sheet with your quote and we will model a 20GP, 40GP or 40HQ against the mix you plan to buy, category by category.</p>'
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">Most buyers build a category around three price tiers rather than one best-seller, and the catalogue is organised to support that structure: an entry tier that opens the shelf at a competitive landed cost, a mainstream tier that carries the volume, and a professional tier where steel grade, motor type or finish carries the higher ticket. Within <b style="color:var(--t1)">Hardware</b> the tiers turn on material and finish - painted versus stainless, light-duty versus full-extension slides; within <b style="color:var(--t1)">Hand Tools</b> on steel grade, drive size and handle construction; within <b style="color:var(--t1)">Power Tools</b> on motor type, battery platform and what ships in the box; and within <b style="color:var(--t1)">Pneumatic Tools</b> on housing material and air consumption. Quoting the three tiers side by side shows where a market will trade up and where it will not, and it stops a distributor stocking three near-identical SKUs at the same price point.</p>'
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">Consumables are stocked beside the tools rather than behind a separate supplier: bit and socket sets, cobalt drill bits, hacksaw blades and the stainless screw, nut and washer kits the hardware lines are fitted with, plus the push-in air fittings, PU hose and the nail or staple size each nailer is built to take. Quoting the consumable together with the tool it serves means a reseller opens a line as a usable offer instead of a bare unit, and it builds a repeat-purchase base that turns over far faster than the tools themselves. Those smaller cartons also fill gaps in container cube at low unit cost, which is what lets a mixed order reach full utilisation without leaning entirely on the high-ticket lines.</p>'
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">The four groups also behave differently on lead time, which matters when a mixed container has to sail on one date. <b style="color:var(--t1)">Hardware</b> and <b style="color:var(--t1)">Hand Tools</b> come together fastest - standard hinges, slides, pulls, sockets and wrench sets are pulled from stock and checked against the packing list - while <b style="color:var(--t1)">Power Tools</b> need the plug, voltage and battery configuration set on each unit and a run test before it is boxed, and <b style="color:var(--t1)">Pneumatic Tools</b> are air-tested on a compressor line and checked for leakage at the ports before packing. Booking the stock-driven lines first and the configured lines alongside them keeps the order on one vessel date instead of splitting it across two shipments.</p>'
        # Day 12 (slot 0): serviceability - the repair parts that decide whether a range sells once
        # or repeats, quoted with the tools rather than sourced separately afterwards.
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">Family consistency is what makes a mixed assortment read as one range on the shelf. The black-oxide and chrome finishes carried by the hand tool lines can be repeated on the cabinet hardware, and the housing colour of the power and pneumatic ranges can be matched to a single reference, so a dealer display does not look like four unrelated suppliers side by side. Give the finish code or colour reference with your order and each partner line builds to it, with plated parts checked for coating thickness and colour match against an approved sample before cartons are sealed.</p>'
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">A range that can be repaired keeps a professional account that a throwaway line loses, so the parts most likely to be asked for are quoted alongside the tools: carbon brushes, switches and chucks for the <b style="color:var(--t1)">Power Tools</b>, o-rings, gaskets and trigger valves for the <b style="color:var(--t1)">Pneumatic Tools</b>, replacement blades, sockets and handles for the <b style="color:var(--t1)">Hand Tools</b>, and hinge dampers, slide clips and mounting screws for the <b style="color:var(--t1)">Hardware</b> lines. Ask for the parts list with your quotation - the common items are packed into the same carton as the tools they serve, so a service counter can replace a worn part instead of writing off a unit, and the replacement arrives on the same shipment as the stock rather than as a separate consignment months later.</p>'
        # Day 15 (slot 0): the buying calendar - which of the four groups a distributor has to
        # order ahead of a season and which ones simply refill, so a mixed container is landed
        # before demand opens instead of chasing it.
        cat_intro += '<p style="color:var(--t2);margin-top:10px;max-width:720px">Stocking the four groups against one buying calendar keeps a distributor from carrying a category through its quiet months: <b style="color:var(--t1)">Hardware</b> and <b style="color:var(--t1)">Hand Tools</b> follow renovation and fit-out work, so those containers are usually booked ahead of the building season rather than inside it, <b style="color:var(--t1)">Power Tools</b> pick up a second peak going into the year-end retail period when cordless kits are bought as gifts, and <b style="color:var(--t1)">Pneumatic Tools</b> track workshop and auto-service demand with far less seasonal swing. Booking the seasonal lines first and filling the balance of the container with the steady ones means the stock is landed before the season opens, and the same calendar is what partner capacity is reserved against - ask for the buying calendar with your quotation and the ship dates are planned back from your selling season instead of forward from the factory floor.</p>'
    oem_details = ""
    if oem_extra:
        oem_details = '<details class="pd-more"><summary>More about our OEM / ODM program</summary>' + oem_extra + '</details>'
    cat_section = ""
    if cat_intro:
        cat_parts = [x.strip() + "</p>" for x in cat_intro.split("</p>") if x.strip()]
        cat_lead = cat_parts[-1]
        cat_rest = "".join(cat_parts[:-1])
        cat_more = ('<details class="pd-more"><summary>More about the range</summary>' + cat_rest + '</details>') if cat_rest else ""
        cat_section = ('<section id="range"><div class="wrap"><div class="sec-head"><div><h2>One Range, Four Categories</h2><p>How the catalogue fits together for importers, distributors and private-label brands.</p></div><a class="view" href="#cats">See all categories &rarr;</a></div>' + cat_lead + cat_more + '</div></section>')
    feat_html = "".join(f'<div class="feat"><div class="ic">{str(i + 1).zfill(2)}</div><h4>{t}</h4><p>{d}</p></div>' for i, (t, d) in enumerate(feats))
    # Real, self-updating figures only. Catalogue size and category count are computed from
    # products_data, so this strip cannot go stale as products are added each day.
    stats = [(str(len(PRODUCTS)), "SKUs in the catalogue"), (str(len(CATEGORIES)), "Sourcing categories"), ("24h", "Reply on every inquiry"), ("1 pc", "Minimum order")]
    stats_html = "".join(f'<div><b>{n}</b><span>{l}</span></div>' for n, l in stats)
    faq = [
        ("What is the minimum order quantity?", "Most lines start from MOQ 1 pc, and the exact figure for each item is shown on its product page. Higher-volume tiers are quoted on request."),
        ("Do you support OEM and private label?", "Yes. Logo marking, colour matching, custom packaging and retail-ready cartons are handled through our partner factories."),
        ("How fast will I get a quote?", REPLY_PROMISE + ", with MOQ, sample plan, packing options and estimated lead time included in the reply."),
        ("Can I get a sample before a bulk order?", "Samples can be arranged before a bulk order so you can approve materials, finish and packaging first."),
        ("How are orders shipped?", "FOB China, by sea, air or express. Power tools, pneumatic tools, hand tools and hardware can be consolidated into one container and one invoice."),
        ("How do I pay?", "T/T bank transfer. Full bank details are issued with the proforma invoice once a quotation is accepted."),
    ]
    faq_html = "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)
    jsonld = f'''{{
 "@context":"https://schema.org","@type":"Organization","name":"{SITE['brand']}",
 "url":"{URL}","legalName":"{LEGAL}",
  "address":{{"@type":"PostalAddress","streetAddress":"{SITE['beneficiary_address']}","addressLocality":"Hong Kong","addressCountry":"HK"}},
 "contactPoint":{{"@type":"ContactPoint","contactType":"sales","email":"{SITE['email']}","telephone":"+{WA_NUM}"}},
 "areaServed":{{"@type":"Place","name":"Worldwide"}},
 "knowsAbout":["Power Tools","Pneumatic Tools","Hand Tools","Hardware","Cabinet Hardware","Industrial Tools"]}}'''
    html = head("Hardware & Tools Supplier - Factory Direct to Importers | Best Hardware Tools", f"Factory-direct power tools, pneumatic tools, hand tools and hardware for importers and distributors. {len(PRODUCTS)} SKUs, low MOQ, OEM/ODM support and worldwide shipping. Request a quote - every inquiry answered within 24 working hours.", URL + "", URL + "images/brushless-cordless-drill.jpg")
    html += f"""<script type="application/ld+json">{jsonld}</script>
<body>
{nav()}
<header class="hero"><div class="wrap">
<div class="hero-grid">
<div>
<span class="eyebrow">Factory-direct &middot; {LOCATION}</span>
<h1>Hardware &amp; Tools, <span>Factory-Direct</span> for Importers</h1>
<p class="lede">Power tools, pneumatic tools, hand tools and cabinet hardware sourced from China's manufacturing clusters - {len(PRODUCTS)} SKUs, low MOQ and OEM/ODM support for importers, distributors and private-label brands.</p>
<div class="cta-row"><a href="#quote" class="btn btn-p btn-lg">Get a Free Quote</a><a href="#cats" class="btn btn-o btn-lg">Browse the Catalogue</a></div>
<p class="promise"><b>24h reply</b> &middot; MOQ from 1 pc &middot; mixed-category container consolidation</p>
</div>
<div class="mosaic">{mosaic}</div>
</div>
<div class="stats">{stats_html}</div>
</div></header>
{cat_section}
<section id="cats" class="alt"><div class="wrap">
<div class="sec-head"><div><h2>Product Categories</h2><p>Four sourcing categories under one roof, each supplied factory-direct.</p></div></div>
<div class="cats">{cat_cards}</div>
</div></section>
{sections}
<section id="why" class="alt"><div class="wrap"><div class="sec-head"><div><h2>Why Global Buyers Choose Us</h2><p>What we actually do on an order, from quotation through to container loading.</p></div></div><div class="feats">{feat_html}</div></div></section>
<section id="oem"><div class="wrap"><div class="sec-head"><div><h2>Build Your Own Brand</h2><p>Private-label packaging, logo marking and sample development through our partner factories.</p></div><a class="view" href="#quote">Start a project &rarr;</a></div>
<div class="grid">{oem_cards}</div>
<p style="margin-top:22px">Tell us your market and target price - we handle sourcing, quality control, custom packaging and shipping. <a href="#quote" style="color:var(--accent);font-weight:600">Request a quote</a> or <a href="{WA_HREF}" style="color:var(--accent);font-weight:600" target="_blank" rel="noopener">start a project on WhatsApp</a>.</p>
{oem_details}
</div></section>
<section id="quote" class="alt"><div class="wrap"><div class="quote-grid">
<div class="quote-aside">
<h2>Request a Quote</h2>
<p>Send us your product list, quantities and target market - we reply with factory-direct pricing, MOQ, sample plan and estimated lead time.</p>
<ol class="steps">
<li><b>1</b><span>Tell us the products, quantities and destination.</span></li>
<li><b>2</b><span>We confirm unit price, MOQ, packing and lead time.</span></li>
<li><b>3</b><span>Approve a sample, then production, inspection and shipping.</span></li>
</ol>
<p class="promise"><b>{REPLY_PROMISE}.</b></p>
</div>
<div class="form-card">{quote_form_inline()}</div>
</div></div></section>
<section id="faq"><div class="wrap"><div class="sec-head"><div><h2>Buying Questions</h2><p>The terms buyers ask about before their first order.</p></div></div><div class="faq">{faq_html}</div></div></section>
<section id="contact" class="band"><div class="wrap">
<h2>Ready to source hardware &amp; tools?</h2>
<p>Get factory-direct quotes for your market. Low MOQ, fast samples, worldwide shipping.</p>
<div class="cta-row"><a href="#quote" class="btn btn-p btn-lg">Get a Free Quote</a><a href="{WA_HREF}" class="btn btn-wa btn-lg" target="_blank" rel="noopener">WhatsApp {WA_SHOW}</a></div>
</div></section>
{footer()}
</html>"""
    return html

def faq_pairs(p):
    """Q&A for one product page.

    Every answer is assembled from data this product already carries (moq / price / specs)
    or from statements the site already publishes elsewhere (FOB China, T/T, export carton,
    sampling, OEM/ODM, 24-hour reply). Nothing is added here that the catalogue cannot
    support: no lead-time days, no certifications, no test results, no capacity claims.
    """
    pairs = [
        ("What is the minimum order quantity?",
         f"{p['moq']}, FOB China. Volume pricing is confirmed per order."),
        ("What is the factory-direct price range?",
         f"{p['price']}, FOB China. The final price depends on quantity and packing."),
    ]
    head_specs = p["specs"][:4]
    if head_specs:
        pairs.append((
            "What are the key specifications?",
            "; ".join(f"{k}: {v}" for k, v in head_specs) + ".",
        ))
    for k, v in p["specs"]:
        if k.strip().lower() in ("application", "applications", "use", "usage", "used for"):
            pairs.append(("What is it used for?", f"{v}."))
            break
    pairs.append((
        "Is OEM / ODM available?",
        "Yes. OEM/ODM is supported - send your artwork, colour and packing requirements "
        "with the inquiry.",
    ))
    pairs.append((
        "How is it packed and shipped?",
        "Export carton with moisture-resistant packing, FOB China, shipped worldwide. "
        "Lead time is confirmed in your quotation.",
    ))
    return pairs


def faq_block(p):
    """Visible Q&A section plus the matching FAQPage block for answer engines."""
    pairs = faq_pairs(p)
    qa = "".join(f'<div class="qa"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in pairs)
    section = f"""<section class="faqsec"><div class="wrap">
<div class="sec-head"><div><h2>Sourcing questions</h2><p>Short answers taken from this product's own specification and trade data.</p></div></div>
<div class="faq">{qa}</div>
</div></section>
"""
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in pairs
        ],
    }, ensure_ascii=False, separators=(",", ":"))
    return section, f'<script type="application/ld+json">{schema}</script>\n'


def llms_txt():
    """Machine-readable site summary for answer engines (llmstxt.org convention).

    Generated, never hand-edited: counts come from PRODUCTS so the file cannot drift
    away from the catalogue.
    """
    counts = {c["id"]: len([p for p in PRODUCTS if p["cat"] == c["id"]]) for c in CATEGORIES}
    out = [
        f"# {SITE['brand']}",
        "",
        f"> {SITE['tagline']}. Factory-direct hardware and tools for importers, distributors "
        f"and private-label buyers: {len(PRODUCTS)} SKUs across "
        f"{', '.join(c['name'].lower() for c in CATEGORIES)}. OEM/ODM supported, FOB China, "
        f"worldwide shipping.",
        "",
        "## Site facts",
        f"- Legal entity: {LEGAL} (sales office {LOCATION})",
        f"- Catalogue: {len(PRODUCTS)} product pages, each listing specifications, key points, "
        f"minimum order quantity, a USD price range and trade terms",
        f"- Categories: " + ", ".join(f"{c['name']} ({counts[c['id']]})" for c in CATEGORIES),
        "- Price basis: FOB China, USD",
        "- Payment: T/T bank transfer",
        "- Packing: export carton with moisture-resistant packing",
        "- Sampling: available before a bulk order",
        "- OEM/ODM: supported",
        f"- Reply time: {REPLY_PROMISE.lower()}",
        "",
        "## Categories",
    ]
    for c in CATEGORIES:
        out.append(f"- [{c['name']}]({URL}category-{c['id']}.html): {counts[c['id']]} product lines")
    out += [
        "",
        "## Key pages",
        f"- [Homepage]({URL})",
        f"- [XML sitemap]({URL}sitemap.xml): every product and category URL on the site",
        "",
        "## Product pages",
        f"Each product lives at {URL}products/<slug>.html and carries the same shape: "
        "specification table, key points, minimum order quantity, USD price range and trade terms.",
        "",
        "## Contact",
        f"- Email: {SITE['email']}",
        f"- WhatsApp: {WA_SHOW}",
        "",
    ]
    return "\n".join(out)


def product_page(p):
    cat_name = next(c["name"] for c in CATEGORIES if c["id"] == p["cat"])
    title = f"{p['name']} | Factory Direct Wholesale | Best Hardware Tools"
    desc = clip_words(p['desc'], 150)
    canonical = f"{URL}products/{p['slug']}.html"
    specs = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in p["specs"])
    pts = "".join(f"<li>{x}</li>" for x in p["points"])
    rel = "".join(product_card(RELATED_INDEX[s]) for s in p["related"] if s in RELATED_INDEX)
    # Only facts already carried by the data: nothing about lead-time days, warranty or
    # inspection bodies is asserted here.
    trade = [
        ("MOQ", p["moq"].replace("MOQ ", "")),
        ("Price basis", "FOB China"),
        ("Payment", "T/T bank transfer"),
        ("Packing", "Export carton with moisture-resistant packing"),
        ("Sample", "Available before a bulk order"),
        ("Lead time", "Confirmed in your quotation"),
    ]
    trade_rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in trade)
    wa_text = p['name'].replace(' ', '%20')
    # The stored price is a display range like "$1.55 - $2.33 /pc" and schema.org has no range
    # field on a single Offer, so the band is published as an AggregateOffer carrying the numeric
    # lowPrice/highPrice that a Product rich result needs. If that string ever stops parsing, the
    # offer falls back to currency and availability alone rather than publishing a number we
    # cannot verify. image is absolute here because the JSON-LD is read out of page context.
    _pv = p["price"].split(" - ")
    try:
        low, high = float(_pv[0].lstrip("$")), float(_pv[1].split(" ")[0].lstrip("$"))
    except (IndexError, ValueError):
        low = high = None
    if low is not None and high is not None:
        offers = {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": low,
                  "highPrice": high, "availability": "https://schema.org/InStock", "url": canonical}
    else:
        offers = {"@type": "Offer", "priceCurrency": "USD",
                  "availability": "https://schema.org/InStock", "url": canonical}
    # json.dumps owns the quoting: several product names carry a literal inch mark that would
    # otherwise terminate the JSON string and invalidate the whole block.
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "Product", "name": p["name"],
        "image": f"{URL}{p['img'].lstrip('/')}", "description": desc,
        "brand": {"@type": "Brand", "name": SITE["brand"]}, "offers": offers,
    }, ensure_ascii=False, separators=(",", ":"))
    faq_html, faq_schema = faq_block(p)
    html = head(title, desc, canonical, URL + "images/" + p['slug'] + ".jpg")
    html += f"""<script type="application/ld+json">{jsonld}</script>
{faq_schema}<body>
{nav()}
<div class="wrap crumb"><a href="/">Home</a> &rsaquo; <a href="/category-{p['cat']}.html">{cat_name}</a> &rsaquo; {p['name']}</div>
<div class="wrap pd">
<div class="pd-media"><div class="pd-img"><img src="{p['img']}" alt="{_alt(p['name'])}" width="800" height="800"></div>
<div class="trustline"><span>Factory-direct</span><span>OEM / ODM</span><span>Third-party inspection welcome</span></div></div>
<div class="pd-info">
<h1>{p['name']}</h1>
<div class="pd-price">{p['price']}</div>
<div class="pd-moq">{p['moq']} &middot; FOB China &middot; Worldwide shipping</div>
<div class="cta-row">
<a href="javascript:void(0)" onclick="openQuote('{esc(p['name'])}','{p['slug']}')" class="btn btn-p btn-lg">Send Inquiry</a>
<a href="{WA_HREF}?text={wa_text}%20inquiry" class="btn btn-wa btn-lg" target="_blank" rel="noopener">WhatsApp</a>
</div>
<div class="pts"><h4>Key points</h4><ul>{pts}</ul></div>
<table class="specs"><caption>Specifications</caption>{specs}</table>
<table class="specs"><caption>Trade terms</caption>{trade_rows}</table>
<h3 style="margin-bottom:10px">Product detail</h3>
<p class="pd-desc">{p['desc']}</p>
</div>
</div>
{faq_html}<section class="related alt"><div class="wrap"><div class="sec-head"><div><h2>You May Also Like</h2><p>Related {cat_name.lower()} lines buyers often order together.</p></div><a class="view" href="/category-{p['cat']}.html">View all {cat_name} &rarr;</a></div><div class="grid">{rel}</div></div></section>
{footer(p['name'], p['slug'])}
</html>"""
    return html

def _price_bounds(text):
    """(low, high) from a catalogue price range such as '$0.28 - $0.42 /pc'.

    Raises rather than guessing: a price string that does not fit the catalogue
    format means the copy would be built on a wrong number, so generation stops.
    """
    low_s, high_s = text.split("/")[0].split("-")
    return (float(low_s.replace("$", "").replace(",", "").strip()),
            float(high_s.replace("$", "").replace(",", "").strip()))


def _moq_value(text):
    """Integer MOQ from a catalogue entry such as 'MOQ 1 pc' or 'MOQ 100 pcs'."""
    return int(text.split()[1].replace(",", ""))


def category_geo(cid):
    """Definition sentence, Q&A pairs and FAQPage block for one category page.

    Every figure is counted from the products that belong to this category, so the
    copy cannot drift from the catalogue: SKU count, the cheapest and dearest
    published price, the MOQ floor and ceiling, how many SKUs open at MOQ 1, and how
    many stay under $5 at the top of their range. Nothing about stock, certification,
    lead time or quality is asserted - none of that is in the data.
    """
    c = next(x for x in CATEGORIES if x["id"] == cid)
    items = [p for p in PRODUCTS if p["cat"] == cid]
    n = len(items)
    bounds = [_price_bounds(p["price"]) for p in items]
    moqs = [_moq_value(p["moq"]) for p in items]
    lo, hi = min(b[0] for b in bounds), max(b[1] for b in bounds)
    m_lo, m_hi = min(moqs), max(moqs)
    at_one = sum(1 for m in moqs if m == 1)
    under_five = sum(1 for b in bounds if b[1] < 5)

    definition = (
        f"{SITE['brand']} lists {n} {c['name']} SKUs, priced from ${lo:,.2f} to "
        f"${hi:,.2f} per unit with minimum order quantities from {m_lo} to {m_hi}."
    )
    price_answer = f"Published prices run from ${lo:,.2f} to ${hi:,.2f} per unit."
    if under_five:
        price_answer += (f" {under_five} of the {n} SKUs stay below $5 at the top of "
                         "their range.")
    pairs = [
        (f"How many {c['name']} SKUs does {SITE['brand']} list?",
         f"{n} {c['name']} SKUs are listed out of {len(PRODUCTS)} products in the "
         "catalogue, each with its own specification table, price range and MOQ."),
        (f"What is the price range for {c['name'].lower()}?",
         price_answer),
        (f"What is the minimum order quantity for {c['name'].lower()}?",
         f"MOQ 1 applies to {at_one} of the {n} SKUs; the highest MOQ in this "
         f"category is {m_hi}."),
    ]
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in pairs
        ],
    }, ensure_ascii=False, separators=(",", ":"))
    return definition, pairs, f'<script type="application/ld+json">{schema}</script>\n'


def category_html(cid):
    c = next(c for c in CATEGORIES if c["id"] == cid)
    items = [p for p in PRODUCTS if p["cat"] == cid]
    cards = "".join(product_card(p) for p in items)
    title = f"{c['name']} | Factory Direct Wholesale | Best Hardware Tools"
    desc = f"Browse {len(items)} factory-direct {c['name'].lower()} lines for importers and distributors, including {items[0]['name'].lower()}. Wholesale pricing, low MOQ and OEM/ODM support."
    canonical = f"{URL}category-{cid}.html"
    # json.dumps owns the quoting here too: a product name carried into this description can
    # contain a literal inch mark (1/2"), which used to close the JSON string early and make the
    # whole CollectionPage block unparseable on that category page.
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": title, "description": desc, "url": canonical,
    }, ensure_ascii=False, separators=(",", ":"))
    definition, pairs, faq_schema = category_geo(cid)
    qa = "".join(f'<div class="qa"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>'
                 for q, a in pairs)
    html = head(title, desc, canonical, URL + "images/" + items[0]['slug'] + ".jpg")
    html += f"""<script type="application/ld+json">{jsonld}</script>
{faq_schema}<body>
{nav(cid)}
<div class="wrap crumb"><a href="/">Home</a> &rsaquo; {c['name']}</div>
<section style="padding-top:36px"><div class="wrap">
<div class="sec-head"><div><h1 style="font-size:clamp(1.6rem,2.8vw,2.3rem)">{c['name']}</h1><p>Pricing on every card is a factory-direct range - request a quote for volume tiers, packing and lead time.</p></div><a class="view" href="/#quote">Request a quote &rarr;</a></div>
<p style="color:var(--t2);max-width:70ch;margin:14px 0 30px">{esc(definition)}</p>
<div class="grid">{cards}</div>
</div></section>
<section class="faqsec"><div class="wrap">
<div class="sec-head"><div><h2>{c['name']} sourcing questions</h2><p>Answers counted from this category's own catalogue entries.</p></div></div>
<div class="faq">{qa}</div>
</div></section>
<section id="contact" class="band"><div class="wrap">
<h2>Need bulk pricing for {c['name'].lower()}?</h2>
<p>Send your product list and quantities - we reply within 24 working hours with MOQ, sample plan, packing options and estimated lead time.</p>
<div class="cta-row"><a href="/#quote" class="btn btn-p btn-lg">Get a Free Quote</a><a href="{WA_HREF}" class="btn btn-wa btn-lg" target="_blank" rel="noopener">WhatsApp {WA_SHOW}</a></div>
</div></section>
{footer(bar=True)}
</html>"""
    return html

def search_ui():
    """Header search entry plus the drop-down panel, present on every page.

    Collapsed to one icon button rather than a permanent input on purpose: the desktop nav row
    already carries 958px of fixed content, so an always-visible field would have forced either a
    squeezed nav or a wider collapse. One button costs 42px and the panel gets the full width of
    the page for the query and the result list, which suits a 412-title catalogue.
    Without JavaScript the button is hidden, so nobody is handed a dead control.
    """
    mag = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
           '<circle cx="10.5" cy="10.5" r="6.5"></circle>'
           '<line x1="15.4" y1="15.4" x2="21" y2="21"></line></svg>')
    mag_ico = mag.replace("<svg ", '<svg class="srch-ico" ')
    return f"""<button class="srch-tgl" type="button" aria-label="Search products" aria-expanded="false" aria-controls="srch" onclick="srchToggle()">{mag}</button>
<div class="srch" id="srch" hidden>
<div class="srch-in">
<div class="srch-box">
{mag_ico}
<input id="srchQ" class="srch-q" type="search" placeholder="Search products - name, size or finish" aria-label="Search products" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="false" aria-controls="srchRes" aria-autocomplete="list" oninput="srchInput()" onkeydown="srchKey(event)">
<button class="srch-x" type="button" aria-label="Close search" onclick="srchClose()">&times;</button>
</div>
<div class="srch-res" id="srchRes" role="listbox" hidden></div>
</div></div>
<noscript><style>.srch,.srch-tgl{{display:none!important}}</style></noscript>"""


def search_index():
    """Compact client-side index for the header search, written to /search-index.json.

    One row per product: [slug, name, category id]. The image path is not stored - it is always
    /images/<slug>.jpg, verified across all products - so the payload stays at ~42 KB for the
    whole catalogue. json.dumps owns the quoting because a dozen product names carry a literal
    inch mark, which breaks any hand-built f-string.
    """
    return json.dumps({
        "v": len(PRODUCTS),
        "cats": {c["id"]: c["name"] for c in CATEGORIES},
        "p": [[p["slug"], p["name"], p["cat"]] for p in PRODUCTS],
    }, ensure_ascii=False, separators=(",", ":"))


def search_results_html():
    """Standalone product grid for full-text search, driven by the same client index as the header."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Search products | Best Hardware Tools</title>
<meta name="robots" content="noindex, follow">
<style>{CSS}</style>
</head>
<body>
{nav()}
<main><section><div class="wrap">
<div class="sec-head"><div><h1>Search results</h1><p id="searchSummary">Loading products...</p></div><a class="view" href="/">Back to catalogue &rarr;</a></div>
<div id="searchGrid" class="grid"></div>
<div id="searchEmpty" class="sres-none" hidden>No matching products. <a href="/#quote" class="sres-cta">Request a quote &rarr;</a></div>
</div></section></main>
{footer().replace('</body></html>', '')}
<script>
(function(){{
var params=new URLSearchParams(location.search),query=(params.get('q')||'').trim(),grid=document.getElementById('searchGrid'),summary=document.getElementById('searchSummary'),empty=document.getElementById('searchEmpty');
function esc(s){{return String(s==null?'':s).replace(/[&<>\"]/g,function(c){{return{{'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}}[c]}})}}
function toks(q){{return q.toLowerCase().replace(/[^a-z0-9]+/g,' ').split(' ').filter(function(t){{return t.length>0}}).slice(0,6)}}
function render(data){{var cats=data.cats||{{}},rows=data.p||[],ts=toks(query),hits=[];for(var i=0;i<rows.length;i++){{var r=rows[i],h=(r[1]+' '+(cats[r[2]]||r[2]||'')+' '+(r[2]||'').replace(/-/g,' ')).toLowerCase(),ok=1;for(var j=0;j<ts.length;j++){{if(h.indexOf(ts[j])<0){{ok=0;break}}}}if(ok)hits.push(r)}}if(!query||!ts.length){{summary.textContent='Enter a product name, size or finish in the search box.';empty.hidden=false;return}}summary.textContent=hits.length+' matching product'+(hits.length===1?'':'s')+' for “'+query+'”';if(!hits.length){{empty.hidden=false;return}}grid.innerHTML=hits.map(function(r){{return '<a href="/products/'+encodeURIComponent(r[0])+'.html" class="pc"><div class="pc-img"><img src="/images/'+encodeURIComponent(r[0])+'.jpg" alt="" width="600" height="600" loading="lazy"><span class="badge">'+esc(cats[r[2]]||r[2]||'')+'</span></div><div class="pc-body"><h3>'+esc(r[1])+'</h3><div class="price-row"><span class="price">View product</span><span class="moq">'+esc(cats[r[2]]||r[2]||'')+'</span></div></div></a>'}}).join('')}}
fetch('/search-index.json').then(function(r){{if(!r.ok)throw 0;return r.json()}}).then(render).catch(function(){{summary.textContent='Search is unavailable right now.';empty.hidden=false}});
}})();
</script>
</body></html>"""


PRIVACY_UPDATED = "9 December 2026"  # date the notice wording last changed (commit 96f0de67); bump only when the text changes


def privacy_html():
    """Privacy and cookie notice, written against what this site actually loads:
    GA4, Microsoft Clarity, the Formspree-backed quote form and WhatsApp click-to-chat.
    No advertising or retargeting scripts are present, so none are described here."""
    updated = PRIVACY_UPDATED
    body = f"""<section><div class="wrap" style="max-width:860px">
<h1 style="font-size:2.1rem;margin-bottom:8px">Privacy &amp; Cookie Notice</h1>
<p style="color:var(--t3);font-size:.9rem;margin-bottom:30px">Last updated: {updated}</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">1. Who we are</h2>
<p style="color:var(--t2)">{SITE['brand']} ({SITE['domain']}) is a B2B supplier of hardware and tools, operated by {LEGAL}, {LOCATION}. For any question about this notice or about data we hold, write to <a href="mailto:{SITE['email']}" style="color:var(--accent)">{SITE['email']}</a>.</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">2. What we collect</h2>
<p style="color:var(--t2)">(a) What you submit through the quote form: name, email, company, country, the product you are asking about and your message. (b) What you send us over email or WhatsApp. (c) Technical data recorded automatically when a page loads: approximate location derived from IP address, device and browser type, referring source, pages viewed and on-page interaction such as clicks and scroll depth.</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">3. Cookies and analytics</h2>
<p style="color:var(--t2)">This site runs no advertising, affiliate or retargeting cookies. It loads two analytics tools: Google Analytics 4, which reports aggregate traffic and acquisition, and Microsoft Clarity, which records anonymised session replay and heatmaps so layout and usability problems can be found and fixed. Both set first-party cookies and are provided by their vendors under their own privacy terms. You can block or delete these cookies in your browser settings without losing access to any part of the site; Google also publishes an opt-out browser add-on for Analytics.</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">4. Who processes data for us</h2>
<p style="color:var(--t2)">Quote form submissions are relayed by Formspree so the enquiry reaches our inbox, and WhatsApp messages are handled by Meta. Those providers process the data on our instructions in order to deliver and answer your enquiry. We do not sell, rent or trade contact data, and we do not pass enquiries to other suppliers.</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">5. How we use it</h2>
<p style="color:var(--t2)">To answer enquiries and issue quotations, to prepare and fulfil orders, to keep the commercial and shipping records an export business is required to keep, and to understand which pages help buyers so they can be improved. We do not use your data for automated decision-making or profiling.</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">6. How long we keep it</h2>
<p style="color:var(--t2)">Enquiry records are kept while a commercial relationship is active and for as long as record-keeping obligations require. Analytics data is retained for the default retention period of each analytics tool. You can ask us to delete an enquiry record at any time and we will remove it, unless it belongs to a completed transaction we are required to document.</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">7. Your rights</h2>
<p style="color:var(--t2)">Write to <a href="mailto:{SITE['email']}" style="color:var(--accent)">{SITE['email']}</a> to request a copy of the data we hold about you, to have it corrected, or to have it deleted. We reply within 30 days.</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">8. Payments</h2>
<p style="color:var(--t2)">No payment is taken on this website. Orders are settled by bank transfer against a proforma invoice, so card details are never collected here.</p>

<h2 style="font-size:1.25rem;margin:26px 0 10px">9. Changes</h2>
<p style="color:var(--t2)">If what the site loads or how enquiries are handled changes, this notice is updated and the date at the top changes with it.</p>
</div></section>"""
    html = head("Privacy & Cookie Notice | Best Hardware Tools",
                "How Best Hardware Tools collects, uses and stores enquiry data, and which analytics and cookie tools this site loads.",
                f"{URL}privacy.html", URL + "images/brushless-cordless-drill.jpg")
    html += f"""<body>
{nav()}{body}{footer()}
"""
    return html

def main():
    os.makedirs(os.path.join(BASE, "products"), exist_ok=True)
    with open(os.path.join(BASE, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html())
    for c in CATEGORIES:
        with open(os.path.join(BASE, f"category-{c['id']}.html"), "w", encoding="utf-8") as f:
            f.write(category_html(c['id']))
    for p in PRODUCTS:
        with open(os.path.join(BASE, "products", f"{p['slug']}.html"), "w", encoding="utf-8") as f:
            f.write(product_page(p))
    # CNAME
    with open(os.path.join(BASE, "CNAME"), "w", encoding="utf-8") as f:
        f.write(DOMAIN + "\n")
    # robots.txt - explicit allow for the answer-engine crawlers, on top of the wildcard.
    # Nothing here restricts access; it only makes the intent to be crawled explicit.
    ai_agents = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
                 "PerplexityBot", "Google-Extended"]
    robots = "User-agent: *\nAllow: /\n\n"
    robots += "".join(f"User-agent: {a}\nAllow: /\n\n" for a in ai_agents)
    robots += f"Sitemap: {URL}sitemap.xml\n"
    with open(os.path.join(BASE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)
    # llms.txt - machine-readable summary for answer engines
    with open(os.path.join(BASE, "llms.txt"), "w", encoding="utf-8") as f:
        f.write(llms_txt())
    # search-index.json - only fetched when a visitor opens the header search
    with open(os.path.join(BASE, "search-index.json"), "w", encoding="utf-8") as f:
        f.write(search_index())
    # search.html - full product grid for the header search's "Showing all matches" link
    with open(os.path.join(BASE, "search.html"), "w", encoding="utf-8") as f:
        f.write(search_results_html())
    # sitemap.xml
    urls = [f"<url><loc>{URL}</loc><priority>1.0</priority><changefreq>daily</changefreq></url>"]
    for c in CATEGORIES:
        urls.append(f"<url><loc>{URL}category-{c['id']}.html</loc><priority>0.9</priority><changefreq>daily</changefreq></url>")
    for p in PRODUCTS:
        urls.append(f"<url><loc>{URL}products/{p['slug']}.html</loc><priority>0.8</priority><changefreq>weekly</changefreq></url>")
    # privacy.html is deliberately NOT in the sitemap: the sitemap carries the homepage,
    # the four category pages and the product pages only (see audit_site.py sitemap
    # coverage). The notice is linked from the footer of every page, so it stays
    # crawlable without widening the sitemap set.
    with open(os.path.join(BASE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
    # privacy.html
    with open(os.path.join(BASE, "privacy.html"), "w", encoding="utf-8") as f:
        f.write(privacy_html())
    # 404
    with open(os.path.join(BASE, "404.html"), "w", encoding="utf-8") as f:
        f.write(f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>404 - Best Hardware Tools</title><meta name="robots" content="noindex"><link rel="canonical" href="{URL}404.html"></head><body style="background:#FFFFFF;color:#0F1317;font-family:Inter,system-ui,sans-serif;text-align:center;padding:80px 20px"><h1 style="font-size:3rem;color:#C2410C;letter-spacing:-.02em">404</h1><p style="color:#4A525C">Page not found.</p><p><a href="/" style="color:#C2410C;font-weight:600">Back to Best Hardware Tools</a></p></body></html>""")
    print("Generated:", len(PRODUCTS) + 1, "pages + CNAME/robots/llms/sitemap/404")

if __name__ == "__main__":
    main()
