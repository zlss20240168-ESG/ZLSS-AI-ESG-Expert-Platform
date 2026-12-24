from copy import deepcopy
from pathlib import Path
import json, re, html as stdhtml
from lxml import html, etree
from topics import TOPICS
from policy import POLICY

ROOT=Path(__file__).resolve().parents[1]
BASE='https://zlss-esg-expert-platform.zlss20240168.chatgpt.site'
SRC=Path(__file__).parent
DIST=ROOT/'dist'
DIST.mkdir(exist_ok=True)
source=(SRC/'base-v13.html').read_text()
original=html.fromstring(source)
mapping=dict(line.split('\t',1) for line in (SRC/'ui-en.tsv').read_text().splitlines() if line.strip())
orig_js=original.xpath('//body/script')[0].text
orig_css=original.xpath('//style')[0].text
pages=['home','services','faqs','experts','order','inquiry','referral','submitted','privacy','terms','not-found']
site_paths={p:('' if p=='home' else p+'/') for p in pages}
site_paths.update({p:'services/'+p+'/' for p in TOPICS})
site_paths['not-found']='404/'
indexable=[p for p in site_paths if p not in ('submitted','not-found')]
meta={
'home':{'zh':('AI × ESG 專家共享平台｜碳盤查、ISO、AI 導入顧問｜智理科服 ZLSS','智理科服 ZLSS 提供線上 ESG 顧問、AI 導入顧問、ISO 14064-1、GHG Protocol、ISO 管理系統差距檢視。專家每小時 NT$3,600，首次 2 小時 NT$7,200。'),'en':('AI × ESG Expert Sharing Platform | Online ISO, GHG & AI Consulting | ZLSS','Book focused online ESG and enterprise AI consulting. ISO 14064-1 GHG inventories, GHG Protocol, ISO management systems and AI readiness. Expert sessions from NT$7,200 for two hours.')},
'services':{'zh':('AI 與 ESG 顧問服務｜GHG Protocol、ISO、碳盤查｜ZLSS','按需預約 ESG 與 AI 專家諮詢。ISO 14064-1、GHG Protocol、ISO 9001、14001、50001、永續揭露與 AI 導入的差距檢視。'),'en':('ESG & AI Consulting Services | ISO, GHG Protocol, Carbon Accounting | ZLSS','Explore focused expert consultations for organizational greenhouse gas inventories, ISO management systems, GHG Protocol, sustainability disclosure and enterprise AI implementation.')},
'faqs':{'zh':('AI × ESG 顧問常見問答｜碳盤查、ISO、點數費率｜ZLSS','31 題常見問答，了解 ESG 與 AI 顧問服務、ISO 14064-1 與 GHG Protocol、價格、線上預約、點數及查證準備。'),'en':('AI & ESG Consulting FAQ | GHG Inventories, ISO & Pricing | ZLSS','Find 31 answers on AI and ESG advisory services, organizational carbon inventories, ISO and GHG Protocol, consultation credits, booking and verification preparation.')},
'experts':{'zh':('AI 與 ESG 專家媒合｜專家、大師線上諮詢｜ZLSS','依 ISO、溫室氣體盤查、永續揭露、AI 導入等問題媒合專家與大師。專家每小時 NT$3,600，大師 NT$7,200。'),'en':('AI & ESG Expert Matching | Expert and Master Advisors | ZLSS','Match your organization with an expert or master advisor for ISO, GHG inventories, sustainability disclosure and AI adoption. Transparent hourly rates and shared credits.')},
'order':{'zh':('ESG 與 AI 顧問費用｜專家諮詢點數與預約價格｜ZLSS','透明費率：專家 NT$3,600／小時，大師 NT$7,200／小時；首次兩小時 NT$7,200，買 10 點送 2 點 NT$36,000，6 個月效期。'),'en':('AI & ESG Consulting Prices | Expert Hourly Rates and Credit Packages | ZLSS','Transparent hourly rates: experts NT$3,600, masters NT$7,200. Try a two-hour expert session for NT$7,200, or buy 10 credits and get 2 free for NT$36,000.')},
'inquiry':{'zh':('預約 AI 與 ESG 專家線上諮詢｜訂購表單｜ZLSS','提交企業 AI、碳盤查、GHG Protocol、ISO 與永續顧問預約需求，選擇首次體驗、12 點方案或使用已購買點數。'),'en':('Book Online AI & ESG Consulting | Appointment Request | ZLSS','Request an online consultation for AI, carbon inventories, GHG Protocol, ISO or ESG. Select a first session, 12-credit package, or use existing credits.')},
'referral':{'zh':('專屬推薦連結產生器｜AI × ESG 專家共享平台｜ZLSS','輸入三位數推薦碼產生分享連結，客戶預約表單自動帶入推薦碼。'),'en':('Referral Link Generator | AI × ESG Expert Sharing Platform | ZLSS','Generate a personal link from a three-digit referral code; the code is carried into the appointment request form.')},
'submitted':{'zh':('已收到預約需求｜ZLSS','預約需求送出後，請等候智理科服確認安排。'),'en':('Appointment Request Submitted | ZLSS','After submitting your request, wait for ZLSS to confirm the arrangements.')}
}
for key,info in POLICY.items():
 meta[key]={lang:(info[lang][0]+('｜ZLSS' if lang=='zh' else ' | ZLSS'),info[lang][1]) for lang in ('zh','en')}
meta['not-found']={'zh':('找不到頁面｜ZLSS','此頁面不存在或已移動。返回首頁或前往服務、價格及預約。'),'en':('Page not found | ZLSS','This page is missing or moved. Return home or find services, pricing and booking.')}
for key,topic in TOPICS.items():
 meta[key]={lang:(topic[lang]['title']+'｜ZLSS' if lang=='zh' else topic[lang]['title']+' | ZLSS',topic[lang]['intro']) for lang in ('zh','en')}

def path(page,lang='zh'):
 return ('/en/' if lang=='en' else '/')+site_paths[page]
def url(page,lang='zh'): return BASE+path(page,lang)
def is_chinese(t):return bool(re.search('[\u3400-\u9fff]',t or ''))
def trs(s):
 if not s or not s.strip():return s
 t=s.strip()
 if t in mapping:return s[:len(s)-len(s.lstrip())]+mapping[t]+s[len(s.rstrip()):]
 if is_chinese(t):raise ValueError('Untranslated visible text: '+repr(t))
 return s

def elt(tag,text=None,**attrs):
 e=etree.Element(tag, {k.rstrip('_').replace('_','-'):v for k,v in attrs.items()})
 if text is not None:e.text=text
 return e

def append_html(e,fragment):e.extend(html.fragments_fromstring(fragment))
def E(s):return stdhtml.escape(s,quote=True)

def parse_faq(txt):
 items=[];cur=None;g=''
 for line in txt.splitlines():
  m=re.match(r'^## ([A-Z])\.\s*(.*)',line)
  q=re.match(r'^### ([A-Z]\d+)\.\s*(.*)',line)
  if m:g=m[1]+'. '+m[2];cur=None
  elif q:cur={'id':q[1],'q':q[2],'a':'','g':g};items.append(cur)
  elif re.match('^#{1,3} ',line):cur=None
  elif cur:cur['a']+=line+'\n'
 for i in items:i['a']=i['a'].replace('**','').strip()
 return items
faq={'zh':parse_faq(original.get_element_by_id('faq-data').text),'en':parse_faq((SRC/'faq-en.md').read_text())}
assert len(faq['zh'])==len(faq['en'])==31
# Qualify existing wording on variable regulatory requirements; no new legal or certification claims.
faq_zh_overrides={
 'B5':'台灣碳費與歐盟 CBAM 是不同制度：前者依台灣適用規則，後者針對適用進口產品及其內含排放。已支付碳價能否扣抵，須依適用 CBAM 規則及證據判斷，並非自動扣抵。應按產品、期間及適用管轄區核對當期官方要求。',
 'E1':'應遵循特定查驗證機構發布的標誌使用規則及適用認可制度。產品、包裝及公司官網可能有不同限制或禁止規定；使用前應向核發機構確認。專家資歷宜以可核實文字敘述，不放未經核准的標誌。'
}
for i in faq['zh']:
 if i['id'] in faq_zh_overrides:i['a']=faq_zh_overrides[i['id']]
for lang in ('zh','en'):
 for i in faq[lang]:
  if lang=='zh':
   i['a']=i['a'].replace('，不會再被四五十萬的整套報價嚇到','，再評估是否需要投入整套輔導')
   i['a']=i['a'].replace('常見報價四五十萬起跳，期程拉很長','費用與期程依專案範圍而異')
   i['a']=i['a'].replace('您不用一次押四五十萬去賭一個沒合作過的顧問','您不必在尚未合作前一次購買完整方案')
  if i['id']=='A12':
   i['a']='保密。諮詢中看到的文件、數據及盤查資料只用於您約定的案件，未經同意不向無關第三方披露，法律要求除外。需要時可先簽保密協議（NDA）再開始。文件僅透過約定的管道提供；不宜留檔的資料可透過視訊畫面共同討論。請勿在公開預約表單提供機密資料。' if lang=='zh' else 'Yes. Documents, data and inventory information reviewed in consultation are used only for your agreed case and are not disclosed to unrelated third parties without consent, except when legally required. A confidentiality agreement (NDA) can be arranged before the session begins. Share files only through agreed channels; if material should not be retained, discuss it by screen sharing. Do not send confidential data through the public booking form.'


def faq_item(i,lang,featured=False):
 d=elt('details',data_faq_group=i['g'],data_faq_id=i['id'])
 d.append(elt('summary',i['q'] if featured else i['id']+'. '+i['q']))
 a=elt('p'); token='【訂購表單】' if lang=='zh' else '[BOOKING]'
 parts=i['a'].split(token); a.text=parts[0]
 for v in parts[1:]:
  l=elt('a','訂購表單' if lang=='zh' else 'booking form',href=path('inquiry',lang));l.tail=v;a.append(l)
 d.append(a);return d
def faq_schema(i,lang):
 a=i['a'].replace('【訂購表單】','訂購表單').replace('[BOOKING]','booking form')
 return {'@type':'Question','name':i['q'],'acceptedAnswer':{'@type':'Answer','text':a}}

def topic_grid(lang):
 h='深入了解各項專家服務' if lang=='zh' else 'Explore specialist consulting topics'
 text='依您面對的標準與業務問題，查看諮詢前需要準備的資料及可討論的成果。' if lang=='zh' else 'Choose a relevant topic to see what to prepare and what a focused consultation can help you assess.'
 links=''.join(f'<a class="card" href="{path(k,lang)}"><h3>{E(v[lang]["title"])}</h3><p>{E(v[lang]["intro"])}</p></a>' for k,v in TOPICS.items())
 return f'<section class="section alt topic-links"><div class="wrap"><h2>{h}</h2><p>{text}</p><div class="grid">{links}</div></div></section>'

def topic_page(key,lang):
 t=TOPICS[key][lang]
 zh=lang=='zh'
 srcs=TOPICS[key]['sources']
 src=''.join(f'<li><a href="{E(link)}" target="_blank" rel="noopener noreferrer">{E(label)}</a></li>' for label,link in srcs)
 refs=f'<section class="section topic-block"><h2>{"標準及框架官方資訊" if zh else "Official standards and framework resources"}</h2><p>{"請以適用的現行規範與正式文件為準；本頁為諮詢服務說明，不是規範全文。" if zh else "Consult the applicable official standards and documentation. This page describes our advisory service, not the full standard."}</p><ul>{src}</ul></section>' if src else ''
 li=lambda arr:''.join(f'<li>{E(x)}</li>' for x in arr)
 other=' · '.join(f'<a href="{path(k,lang)}">{E(v[lang]["title"])}</a>' for k,v in TOPICS.items() if k!=key)
 return html.fromstring(f'''<div id="topic" class="page active"><div class="wrap"><div class="pagehero topic-hero"><p><a href="{path('services',lang)}">{'服務主題' if zh else 'Consulting services'}</a></p><h1>{E(t['title'])}</h1><p class="lead">{E(t['intro'])}</p><div class="actions"><a class="btn" href="{path('inquiry',lang)}">{'預約專家諮詢' if zh else 'Book a consultation'}</a><a class="phone" href="{path('order',lang)}">{'查看費率' if zh else 'View pricing'}</a></div></div><section class="section topic-block"><h2>{'適合哪些企業？' if zh else 'Who is this for?'}</h2><p>{E(t['who'])}</p><h2>{'專家如何協助？' if zh else 'How can an expert help?'}</h2><p>{E(t['method'])}</p></section><section class="section topic-block"><div class="grid"><div class="card"><h2>{'諮詢前準備資料' if zh else 'Prepare for the consultation'}</h2><ul>{li(t['evidence'])}</ul></div><div class="card"><h2>{'兩小時可優先討論的成果' if zh else 'What to prioritize in two hours'}</h2><ul>{li(t['outcomes'])}</ul></div></div></section><section class="section topic-block"><h2>{'服務費率與範圍' if zh else 'Rates and scope'}</h2><p>{'專家每小時 NT$3,600（1 點）；大師每小時 NT$7,200（2 點），每次至少 2 小時，全部線上。首次專家體驗 NT$7,200／2 點。買 10 點送 2 點：NT$36,000／12 點，效期 6 個月。一般預約請提前 3 天，急件以大師價計費並先確認可安排。' if zh else 'Expert NT$3,600/hour (1 credit); master NT$7,200/hour (2 credits), minimum two hours, online only. First expert session NT$7,200 for 2 credits. Buy 10 credits and receive 2 extra for NT$36,000, valid six months. Book standard sessions three days in advance; urgent requests use the master rate, subject to availability.'}</p><p>{'本服務提供差距檢視、專家指導與優先順序討論，由企業團隊執行；不代替獨立查證、認證、確信或法律判斷，不保證特定結果。實際討論範圍依資料與預約時間確認。' if zh else 'Our service provides gap assessment, expert guidance and prioritization for your team to implement. It does not substitute for independent verification, certification, assurance or legal advice, or guarantee an outcome. The scope depends on available evidence and agreed appointment time.'}</p><a class="btn" href="{path('inquiry',lang)}">{'填寫訂購與預約表單' if zh else 'Open appointment request'}</a></section>{refs}<section class="section topic-block"><h2>{'其他服務' if zh else 'Related services'}</h2><p class="related-links">{other}</p></section></div></div>''')

def build_js():
 # Retain the v13 player exactly except language-specific messages and page guards.
 player=orig_js[orig_js.index('// The three carousel buttons'):]
 for zh,en in {
 '瀏覽器已阻擋有聲自動播放，點一下「播放影片」即可開始。':'Your browser blocked autoplay with sound. Select Play video to begin.',
 '若影片無法在網站內播放，請使用下方 YouTube 連結觀看。':'If the video cannot play here, use the YouTube links below.',
 '您可直接使用播放器的播放鍵，或在 YouTube 開啟影片。':'Use the player’s play button or open the video on YouTube.'}.items():
  player=player.replace("'"+zh+"'",f"L({json.dumps(zh,ensure_ascii=False)},{json.dumps(en,ensure_ascii=False)})")
 player=player.replace("function isVideoHome(){return document.getElementById('home').classList.contains('active')}","function isVideoHome(){return Boolean(document.getElementById('home'))}")
 player='if (document.getElementById("video-player")){\n'+player+'\n}'
 booking=orig_js[orig_js.index('/* Referral tracking'):orig_js.index('/* Existing referral-code')]
 # Preserve original tracking shared across pages and localized routes. Guard form-only behavior.
 booking=booking.replace("if(trackedReferral){","if(trackedReferral&&bookingForm){")
 booking=booking.replace(" const note=document.getElementById('ref-note');note.hidden=false;note.textContent='您的推薦碼：'+trackedReferral+'，已自動帶入訂購表單。';","")
 # Ref note lives on pricing page, not on booking page.
 booking=booking.replace("const urgency=document.getElementById",'''const note=document.getElementById('ref-note');
if(trackedReferral&&note){note.hidden=false;note.textContent=L('您的推薦碼：'+trackedReferral+'，已自動帶入訂購表單。','Your referral code: '+trackedReferral+'. It will be added to the booking form.');}
if(bookingForm){
const urgency=document.getElementById''',1)
 booking=booking.replace("if(urgent&&plan.selectedIndex>0&&plan.selectedIndex!==3&&plan.selectedIndex!==5)plan.selectedIndex=3;",'''// Only the three approved order packages remain. Never silently select a different plan.
 const trial=plan.options[1];
 trial.disabled=urgent;
 if(urgent&&plan.selectedIndex===1)plan.value='';''')
 for zh,en in {'（選填）':'(optional)','正在送出，請完成郵件服務的安全驗證（如出現）。':'Submitting. Complete email-service security verification if prompted.','送出前請確認資料正確。這不是付款或預約確認。':'Please confirm your details before submitting. This is not a payment or appointment confirmation.'}.items():
  booking=booking.replace("'"+zh+"'",f"L({json.dumps(zh,ensure_ascii=False)},{json.dumps(en,ensure_ascii=False)})")
 booking=booking.replace('bookingDate.min=today;','bookingDate.min=today; deadline.min=today;')
 booking+='\n}'
 booking += '''
document.querySelectorAll('[data-clear-referral]').forEach(button=>button.addEventListener('click',()=>{
 try{sessionStorage.removeItem(referralKey)}catch{}
 const here=new URL(location.href);here.searchParams.delete('ref');history.replaceState(null,'',here.href);
 for(const link of document.querySelectorAll('a[href]')){
  const to=new URL(link.href,location.origin);
  if(to.origin===location.origin&&to.searchParams.has('ref')){to.searchParams.delete('ref');link.href=to.href}
 }
 for(const id of ['booking-ref','booking-ref-source','referral-code']){const e=document.getElementById(id);if(e)e.value=''}
 for(const id of ['booking-ref-help','ref-note','referral-result']){const e=document.getElementById(id);if(e)e.hidden=true}
 const status=document.getElementById('referral-clear-status');if(status)status.textContent=L('已清除本分頁推薦碼。','Referral code cleared for this tab.');
}));
'''

 ref=orig_js[orig_js.index('/* Existing referral-code'):orig_js.index('// The three carousel buttons')]
 ref=ref.replace("const canonicalHome='https://zlss-esg-expert-platform.zlss20240168.chatgpt.site/';","const canonicalHome='https://zlss-esg-expert-platform.zlss20240168.chatgpt.site'+langPrefix;")
 ref=ref.replace("const url=new URL(location.href);url.search='';url.searchParams.set('ref',code);url.hash='inquiry';return url.href;","const url=new URL(langPrefix+'inquiry/',location.origin);url.searchParams.set('ref',code);return url.href;")
 for zh,en in {'請輸入 001～999 的三位數推薦碼，例如 001 或 168。':'Enter a three-digit referral code from 001 to 999, such as 001 or 168.','已產生推薦連結，可複製後分享。':'Your referral link is ready to copy and share.','已複製！可以直接貼到 LINE 或 Email。':'Copied! Paste the link into LINE or email.','已選取網址，請使用複製功能或 Ctrl+C（Mac：⌘C）。':'Link selected. Copy it with your browser or Ctrl+C (Mac: Command+C).'}.items():
  ref=ref.replace("'"+zh+"'",f"L({json.dumps(zh,ensure_ascii=False)},{json.dumps(en,ensure_ascii=False)})")
 ref='if(document.getElementById("referral-generator")){\n'+ref+'\n}'
 common='''const english=document.documentElement.lang==='en';
const langPrefix=english?'/en/':'/';
const L=(zh,en)=>english?en:zh;
// Existing hash links continue to work, while all navigation now uses stable crawlable routes.
function legacyRoute(){
 const hash=location.hash.slice(1); if(!hash)return;
 const paths=['home','services','faqs','experts','order','inquiry','submitted','referral'];
 const target=hash.startsWith('svc-')?'services':hash;
 if(!paths.includes(target))return;
 const destination=langPrefix+(target==='home'?'':target+'/');
 if(location.pathname!==destination){
  const to=new URL(destination,location.origin);to.search=location.search;if(hash.startsWith('svc-'))to.hash=hash;
  location.replace(to.href);
 }
}
legacyRoute(); window.addEventListener('hashchange',legacyRoute);
// Preserve the referral code and other query parameters without putting them into canonical URLs.
for(const a of document.querySelectorAll('a[href^="/"]')){
 const to=new URL(a.getAttribute('href'),location.origin);
 if(to.origin!==location.origin)continue;
 for(const [name,value] of new URLSearchParams(location.search))if(!to.searchParams.has(name))to.searchParams.append(name,value);
 if(a.hasAttribute('data-language-link')&&location.hash.startsWith('#svc-'))to.hash=location.hash;
 a.href=to.href;
}
const faqList=document.getElementById('faq-list');
if(faqList){
 const groups=document.getElementById('filters'),search=document.getElementById('search'),count=document.getElementById('count');
 const answers=[...faqList.querySelectorAll('details')];const all=L('全部','All');let selected=all;
 for(const value of [all,...new Set(answers.map(a=>a.dataset.faqGroup))]){
  const b=document.createElement('button');b.type='button';b.textContent=value;b.addEventListener('click',()=>{selected=value;render()});groups.append(b)
 }
 function render(){const term=search.value.trim().toLowerCase();let n=0;for(const a of answers){const show=(selected===all||a.dataset.faqGroup===selected)&&a.textContent.toLowerCase().includes(term);a.hidden=!show;if(show)n++}
 count.textContent=L('找到 '+n+' 題',n+' questions found');
 for(const b of groups.children){const on=b.textContent===selected;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))}
 }search.addEventListener('input',render);render();
}
'''
 return common+'\n'+booking+'\n'+ref+'\n'+player+'\n'

# Shared local assets; no font CDN or added tracking scripts.
css=orig_css+'''
/* Policy pages, skip navigation and referral clearing */
.skip-link{position:absolute;top:8px;left:10px;z-index:9999;transform:translateY(-180%);padding:10px 18px;border-radius:8px;background:#fff;color:var(--ink);font-weight:700;box-shadow:0 0 0 2px var(--ink)}.skip-link:focus{transform:none}.policy-wrap{max-width:940px;margin-inline:auto}.policy-section{padding:20px 0;border-bottom:1px solid var(--line)}.policy-section h2{font-size:1.35rem;margin:0 0 10px}.policy-section p{max-width:850px}.policy-section a,.privacy-form-note a{text-decoration:underline;color:var(--ink);font-weight:700}.policy-date,.privacy-form-note{font-size:.9rem;color:var(--muted)}.privacy-form-note{margin:14px 0 7px}.text-action{background:none;border:0;padding:3px 0;color:var(--ink);text-decoration:underline;font:inherit;cursor:pointer;text-align:left;align-self:flex-start}.text-action:focus-visible,.skip-link:focus-visible{outline:2px solid var(--ink);outline-offset:3px}#svc-customer-carbon{scroll-margin-top:120px}.footer .actions{flex-wrap:wrap}

/* Accessible language navigation and crawlable topic content. */
.language-switch{display:flex;align-items:center;gap:9px;font-size:.87rem;white-space:nowrap;flex-shrink:0}
.language-switch a{font-weight:700;text-decoration:underline;text-underline-offset:3px}
.language-switch a[aria-current="true"]{text-decoration:none;color:var(--muted)}
.header{gap:16px}.nav{gap:13px}.brand{min-width:0}.brand small{display:block}.language-switch .sep{color:var(--muted)}
html[lang="en"] .brand small{max-width:222px;white-space:normal;line-height:1.25}
html[lang="en"] .platform-banner h1 span{white-space:normal}
html[lang="en"] .platform-banner h1{font-size:clamp(2rem,4.9vw,3.8rem)}
html[lang="en"] .hero .problem-slogan{font-size:clamp(2rem,4.1vw,3.4rem)}
html[lang="en"] .platform-specialties a{text-align:center}
.topic-hero{max-width:880px}.topic-hero h1{font-size:clamp(2rem,4.2vw,3.5rem);overflow-wrap:anywhere}
.topic-block{padding:26px 0}.topic-block h2{font-size:clamp(1.45rem,2.5vw,2.15rem);margin:8px 0 15px}
.topic-block p{max-width:850px}.topic-block li{margin-bottom:8px}.topic-links .card h3{overflow-wrap:anywhere}
.related-links a{display:inline-block;margin-right:8px;color:var(--ink)}.seo-intro{max-width:850px;margin-top:12px}
[hidden]{display:none !important}
@media(max-width:1040px){.header{flex-wrap:wrap;padding:12px 0}.nav{order:4;width:100%;overflow-x:auto;white-space:nowrap;margin-left:0}.language-switch{margin-left:auto}}
@media(max-width:600px){.header{gap:9px 13px}.brand{max-width:60%}.brand b{font-size:.92rem}.brand small{font-size:.78rem}.language-switch{font-size:.77rem;margin-left:auto;gap:5px}.header>.phone{padding:7px 11px;white-space:nowrap;font-size:.84rem}.nav{gap:13px}.topic-block{padding:20px 0}.topic-block .card{padding:20px}.topic-links .card{padding:20px}}
'''
assets=DIST/'assets'; assets.mkdir(exist_ok=True)
(assets/'site.css').write_text(css)
(assets/'site.js').write_text(build_js())

def add_schema(head,page,lang):
 zh=lang=='zh'; language='zh-Hant' if zh else 'en'; u=url(page,lang)
 org={'@type':'Organization','@id':BASE+'/#organization','name':'智理科服 ZLSS' if zh else 'ZLSS','alternateName':['ZLSS','智理科服'],'url':BASE+'/','email':'zlss20240168@gmail.com','telephone':'+886-913-955-339','contactPoint':{'@type':'ContactPoint','contactType':'customer service','telephone':'+886-913-955-339','availableLanguage':['zh-Hant','en']}}
 website={'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'AI × ESG 專家共享平台' if zh else 'AI × ESG Expert Sharing Platform','publisher':{'@id':org['@id']},'inLanguage':['zh-Hant','en']}
 webpage={'@type':'WebPage','@id':u+'#webpage','url':u,'name':meta[page][lang][0],'description':meta[page][lang][1],'isPartOf':{'@id':website['@id']},'publisher':{'@id':org['@id']},'inLanguage':language}
 graph=[org,website,webpage]
 if page in TOPICS or page=='services':
  service={'@type':'Service','@id':u+'#service','url':u,'name':TOPICS[page][lang]['title'] if page in TOPICS else ('AI × ESG 專家線上諮詢' if zh else 'AI and ESG online expert consulting'),'description':meta[page][lang][1],'provider':{'@id':org['@id']},'serviceType':TOPICS[page][lang]['title'] if page in TOPICS else ('企業 AI 與 ESG 顧問' if zh else 'Enterprise AI and ESG consulting'),'availableChannel':{'@type':'ServiceChannel','serviceUrl':url('inquiry',lang)},'offers':{'@type':'Offer','name':'首次專家體驗 2 小時／2 點' if zh else 'First expert session: 2 hours / 2 credits','price':'7200','priceCurrency':'TWD','url':url('order',lang)}}
  graph.append(service);webpage['mainEntity']={'@id':service['@id']}
 if page=='faqs':
  graph.append({'@type':'FAQPage','@id':u+'#faq','url':u,'inLanguage':language,'mainEntity':[faq_schema(x,lang) for x in faq[lang]]})
 if page=='home':
  # The existing three videos did not provide verified publication dates; don't fabricate them.
  for n,id in enumerate(['cYRTt4Xi7m0','wmWwgB4k-SA','x_O6fHDfh00'],1):
   graph.append({'@type':'VideoObject','@id':u+'#video-'+str(n),'name':('平台介紹影片 '+str(n)) if zh else ('Platform introduction video '+str(n)),'description':'AI × ESG 專家共享平台的介紹影片。' if zh else 'Introduction video for the AI × ESG Expert Sharing Platform.','url':'https://youtube.com/shorts/'+id,'embedUrl':'https://www.youtube-nocookie.com/embed/'+id,'publisher':{'@id':org['@id']}})
 script=elt('script',type='application/ld+json');script.text=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')).replace('</','<\\/');head.append(script)

def build_page(page,lang):
 zh=lang=='zh'; doc=deepcopy(original); head=doc.xpath('//head')[0]; body=doc.xpath('//body')[0]; main=doc.xpath('//main')[0]; doc.set('lang','zh-Hant' if zh else 'en')
 # Remove other page bodies rather than leaving duplicated hidden content in each indexed HTML.
 if page in POLICY or page=='not-found':
  for child in list(main):main.remove(child)
  if page in POLICY:
   title,desc,sections=POLICY[page][lang]
   blocks=''.join(f'<section class="section policy-section"><h2>{E(h)}</h2><p>{p}</p></section>' for h,p in sections)
   main.append(html.fromstring(f'<div id="{page}" class="page active"><div class="wrap policy-wrap"><div class="pagehero"><h1>{E(title)}</h1><p class="lead">{E(desc)}</p><p class="policy-date">{"更新日期：2026-12-24" if zh else "Last updated: 2026-12-24"}</p></div>{blocks}</div></div>'))
  else:
   links=[('home','首頁','Home'),('services','服務','Services'),('faqs','常見問答','FAQ'),('experts','專家','Experts'),('order','訂購','Pricing'),('inquiry','預約','Booking'),('referral','推薦連結','Referral')]
   cards=''.join(f'<a class="phone" href="{path(key,lang)}">{z if zh else e}</a>' for key,z,e in links)
   main.append(html.fromstring(f'<div id="not-found" class="page active"><div class="wrap policy-wrap"><div class="pagehero"><p class="policy-date">404</p><h1>{"找不到頁面" if zh else "Page not found"}</h1><p class="lead">{"這個頁面可能已移動或不存在，請使用以下連結繼續瀏覽。" if zh else "This page may have moved or does not exist. Continue using one of the links below."}</p><div class="actions"><a class="btn" href="{path('home',lang)}">{"返回首頁" if zh else "Return home"}</a><a class="phone" href="tel:0913955339">0913-955-339</a></div><section class="section topic-block"><h2>{"繼續瀏覽" if zh else "Continue browsing"}</h2><div class="actions">{cards}</div></section></div></div></div>'))
 elif page in TOPICS:
  for child in list(main):main.remove(child)
  main.append(topic_page(page,lang))
 else:
  for child in list(main):
   if child.get('id')!=page:main.remove(child)
  main[0].set('class','page active')
  if page=='inquiry':
   plan=doc.get_element_by_id('booking-plan')
   keep=['','首次體驗／專家 2 小時（NT$7,200／2 點）','買 10 點送 2 點（NT$36,000／12 點）','使用已購買點數']
   for o in list(plan):
    if o.tag=='option' and o.text_content().strip() not in keep and o.get('value')!='':plan.remove(o)
   for o in plan.xpath('./option'):
    if o.get('value')=='':
     o.set('disabled','disabled');o.set('selected','selected')
   for i in doc.xpath('//input[@name="_next"]'):i.set('value',url('submitted',lang))
   for i in doc.xpath('//input[@name="_url"]'):i.set('value',url('inquiry',lang))
  # Preserve backend form option values, while translating the visible option labels.
  for option in main.xpath('.//option'):
   if option.get('value') is None:option.set('value',option.text_content().strip())
  if not zh:
   for e in main.iter():
    if e.tag not in ('script','style'):
     e.text=trs(e.text);e.tail=trs(e.tail)
     for a in ('placeholder','aria-label','title','alt'):
      if e.get(a): e.set(a,trs(e.get(a)))
 # Translate original header/footer in both locale sets.
 if not zh:
  for part in doc.xpath('//header|//footer'):
   for e in part.iter():
    e.text=trs(e.text);e.tail=trs(e.tail)
    for a in ('placeholder','aria-label','title','alt'):
     if e.get(a):e.set(a,trs(e.get(a)))
 if page=='inquiry':
  urgent_note=doc.get_element_by_id('booking-urgent-note')
  urgent_note.text += ' 急件不適用首次體驗方案，請選購 12 點方案或使用已購買點數。' if zh else ' Urgent requests are not eligible for the first expert session; select the 12-credit package or use existing credits.'
 if page=='inquiry':
  consent=doc.xpath('//label[@class="booking-consent"]/span')[0]
  consent.text='我已閱讀' if zh else 'I have read the '
  a=elt('a','隱私權政策' if zh else 'Privacy Policy',href=path('privacy',lang),target='_blank',rel='noopener'); a.tail='，同意智理科服為本次詢問、訂購、預約及聯絡處理上述資料，並由 FormSubmit 轉送至智理科服業務信箱。' if zh else ' and consent to ZLSS processing these details for this inquiry, order, booking and contact, and to FormSubmit forwarding them to the ZLSS business mailbox.'
  consent.append(a)
  para=elt('p',class_='privacy-form-note');para.text='資料將經第三方表單與郵件服務處理。提交前請參閱' if zh else 'Your details are processed by third-party form and email services. Before submitting, review the '
  aa=elt('a','資料處理告知' if zh else 'data notice',href=path('privacy',lang),target='_blank',rel='noopener');aa.tail='及' if zh else ' and ';para.append(aa)
  bb=elt('a','服務條款' if zh else 'service terms',href=path('terms',lang),target='_blank',rel='noopener');bb.tail='。送出並非付款或預約確認。' if zh else '. Submission is not payment or appointment confirmation.';para.append(bb)
  consent_label=consent.getparent();consent_label.addprevious(para)
  ref_field=doc.get_element_by_id('booking-ref').getparent()
  ref_field.append(elt('small','推薦碼在本分頁工作階段保留；可清除或修改。' if zh else 'Referral codes are kept for this tab’s session; you may clear or change them.'))
  ref_field.append(elt('button','清除推薦碼' if zh else 'Clear referral code',type='button',data_clear_referral='',class_='text-action'))
  ref_field.append(elt('small',id='referral-clear-status',role='status',aria_live='polite'))
 if page=='referral':
  intro=doc.xpath('//*[@class="referral-intro"]/p')[0]
  intro.text='輸入您的三位數推薦碼，複製專屬網址分享給客戶。客戶由該網址進入時，預約表單自動帶入推薦碼。' if zh else 'Enter your three-digit referral code, copy the link and share it. An appointment opened from the link will carry the code.'
  hint=doc.get_element_by_id('referral-code-hint')
  hint.text='輸入 001～999 的三位數碼（例如 001、168、999）。系統僅檢查格式；推薦資格與歸屬由智理科服核對確認。' if zh else 'Enter three digits from 001 to 999 (e.g. 001, 168, 999). This checks the format only; ZLSS verifies referral eligibility and attribution.'
  doc.xpath('//*[@class="referral-steps"]//li')[0].text='輸入您的推薦碼，產生並複製專屬網址。' if zh else 'Enter your referral code, generate and copy the link.'
  panel=doc.xpath('//*[@class="referral-panel"]')[0]
  notice=elt('p','推薦網址的有效格式碼會保存在目前瀏覽分頁的 sessionStorage；關閉分頁通常清除。重新開啟含碼網址會再次帶入，不需要時可清除。' if zh else 'A valid-format code in a referral link is stored for this browser tab’s session (sessionStorage); closing the tab normally clears it. Opening a URL with a code can set it again. Clear it if not needed.',class_='referral-hint')
  panel.append(notice);panel.append(elt('button','清除本分頁推薦碼' if zh else 'Clear this tab’s referral code',type='button',data_clear_referral='',class_='text-action'));panel.append(elt('p',id='referral-clear-status',role='status',aria_live='polite'))
 if page=='services':
  cards=doc.get_element_by_id('svc-carbon').xpath('.//*[@class="card"]')
  if len(cards)>1:cards[1].set('id','svc-customer-carbon')
 if page=='home':
  carbon=doc.xpath('//main//a[@href="#svc-carbon"]')
  for a in carbon:
   if a.text_content().strip().startswith('03'):a.set('href','#svc-customer-carbon')
  for frame in doc.xpath('//iframe[@id="video-player"]'):frame.set('loading','lazy')
 # Convert legacy internal nav to true crawlable locale URLs, preserving service anchors.
 for a in doc.xpath('//a[starts-with(@href,"#")]'):
  h=a.get('href')[1:]
  if h.startswith('svc-'):a.set('href',path('services',lang)+'#'+h)
  elif h in site_paths:a.set('href',path(h,lang))
 # Replace home specialty links with standalone service pages for topic relevance.
 if page=='home':
  spec=doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," platform-specialties ")]//a')
  if len(spec)==2:spec[0].set('href',path('ai-consulting',lang));spec[1].set('href',path('esg-consulting',lang))
  featured=doc.get_element_by_id('featured')
  for n in ['A1','A4','A6','A9','A10','A12']:featured.append(faq_item(next(x for x in faq[lang] if x['id']==n),lang,featured=True))
  # Add crawlable topic links, text supporting the H1 and accurate provider context.
  append_html(main[0],topic_grid(lang))
 elif page=='services':
  append_html(main[0],topic_grid(lang))
 elif page=='faqs':
  for i in faq[lang]:doc.get_element_by_id('faq-list').append(faq_item(i,lang))
  doc.get_element_by_id('count').text='共 31 題' if zh else '31 questions'
 # Header language switch, with reciprocal locale paths and no language redirects.
 header=doc.xpath('//header/div')[0]; nav=header.xpath('./nav')[0]
 switch=elt('div',class_='language-switch',aria_label='語言' if zh else 'Language')
 for k,(label,lng) in enumerate([('繁體中文','zh'),('English','en')]):
  a=elt('a',label,href=path(page,lng),hreflang='zh-Hant' if lng=='zh' else 'en')
  a.set('data-language-link',''); a.set('aria-current','true' if lng==lang else 'false')
  if k:switch.append(elt('span','|',class_='sep',aria_hidden='true'))
  switch.append(a)
 header.insert(header.index(nav)+1,switch)
 for a in nav.xpath('.//a'):
  target='services' if page in TOPICS else page
  a.set('aria-current','page' if a.get('href')==path(target,lang) else 'false')
 nav.set('aria-label','主要導覽' if zh else 'Main navigation')
 if not zh:
  for a in nav.xpath('./a'):
   if a.get('href')==path('experts',lang):a.text='Experts'
   if a.get('href')==path('inquiry',lang):a.text='Booking'
 main.set('id','main-content');main.set('tabindex','-1')
 body.insert(0,elt('a','跳至主要內容' if zh else 'Skip to main content',href='#main-content',class_='skip-link'))
 foot=doc.xpath('//footer/div')[0]
 actions=foot.xpath('./div[@class="actions"]')[0]
 actions.append(elt('a','隱私權政策' if zh else 'Privacy Policy',href=path('privacy',lang)))
 actions.append(elt('a','服務條款' if zh else 'Service Terms',href=path('terms',lang)))
 for img in doc.xpath('//img'):
  if img.get('alt') is None:img.set('alt','');img.set('aria-hidden','true')
 # Remove old inline styles and scripts, including duplicate FAQ data text.
 for e in list(head):
  if e.tag in ('title','style','script') or (e.tag=='meta' and (e.get('property') or e.get('name')=='description')):head.remove(e)
 for e in body.xpath('./textarea[@id="faq-data"]|./script'):body.remove(e)
 title,desc=meta[page][lang]
 head.append(elt('title',title))
 head.append(elt('meta',name='description',content=desc))
 head.append(elt('meta',name='robots',content='noindex, follow' if page in ('submitted','not-found') else 'index, follow, max-image-preview:large'))
 head.append(elt('link',rel='canonical',href=url(page,lang)))
 for lng,code in [('zh','zh-Hant'),('en','en'),('zh','x-default')]:head.append(elt('link',rel='alternate',hreflang=code,href=url(page,lng)))
 for k,v in {'og:title':title,'og:description':desc,'og:type':'website','og:url':url(page,lang),'og:site_name':'AI × ESG 專家共享平台' if zh else 'AI × ESG Expert Sharing Platform','og:locale':'zh_TW' if zh else 'en_US','og:locale:alternate':'en_US' if zh else 'zh_TW'}.items():head.append(elt('meta',property=k,content=v))
 for k,v in {'og:image':BASE+'/assets/share-'+lang+'.png','og:image:type':'image/png','og:image:width':'1200','og:image:height':'630','og:image:alt':'智理科服 AI × ESG 專家共享平台｜0913-955-339' if zh else 'ZLSS AI × ESG Expert Sharing Platform | 0913-955-339'}.items():head.append(elt('meta',property=k,content=v))
 head.append(elt('meta',name='twitter:card',content='summary_large_image'))
 head.append(elt('meta',name='twitter:image',content=BASE+'/assets/share-'+lang+'.png'))
 head.append(elt('meta',name='twitter:image:alt',content='智理科服 AI × ESG 專家共享平台' if zh else 'ZLSS AI × ESG Expert Sharing Platform'))
 head.append(elt('link',rel='icon',href='/favicon.ico',type='image/x-icon'))
 head.append(elt('link',rel='apple-touch-icon',href='/apple-touch-icon.png',sizes='180x180'))
 head.append(elt('meta',name='twitter:title',content=title));head.append(elt('meta',name='twitter:description',content=desc))
 head.append(elt('link',rel='stylesheet',href='/assets/site.css'))
 add_schema(head,page,lang)
 body.append(elt('script',src='/assets/site.js',defer='defer'))
 # lxml HTML serialization preserves form endpoints and JS semantics and escapes ordinary text.
 out=DIST/path(page,lang).lstrip('/')/'index.html';out.parent.mkdir(parents=True,exist_ok=True)
 out.write_bytes(b'<!doctype html>\n'+etree.tostring(doc,method='html',encoding='utf-8'))
 return out

for lang in ('zh','en'):
 for page in site_paths:
  generated=build_page(page,lang)
  if page=='not-found':
   (DIST/('en/' if lang=='en' else '')/'404.html').write_bytes(generated.read_bytes())

# Valid XML, with each page's reciprocal language mappings.
NS='http://www.sitemaps.org/schemas/sitemap/0.9'; XHTML='http://www.w3.org/1999/xhtml'
root=etree.Element('{'+NS+'}urlset',nsmap={None:NS,'xhtml':XHTML})
for page in indexable:
 for lang in ('zh','en'):
  u=etree.SubElement(root,'{'+NS+'}url');etree.SubElement(u,'{'+NS+'}loc').text=url(page,lang)
  for lng,code in [('zh','zh-Hant'),('en','en'),('zh','x-default')]:
   etree.SubElement(u,'{'+XHTML+'}link',rel='alternate',hreflang=code,href=url(page,lng))
(DIST/'sitemap.xml').write_bytes(etree.tostring(root,encoding='UTF-8',xml_declaration=True,pretty_print=True))
(DIST/'robots.txt').write_text('User-agent: *\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n\nSitemap: '+BASE+'/sitemap.xml\n')
llms=['# ZLSS AI × ESG Expert Sharing Platform / 智理科服 AI × ESG 專家共享平台','> Online expert consultations for organizational GHG inventories, ISO management systems, sustainability disclosure and enterprise AI adoption. Expert NT$3,600/hour; master NT$7,200/hour; minimum 2 hours. Advice only, not independent certification or verification.','> 線上 AI 與 ESG 專家諮詢，專家 NT$3,600／小時、大師 NT$7,200／小時，每次至少 2 小時。提供指導而非獨立驗證或代做。','## 繁體中文 / Traditional Chinese']
for page in indexable:llms.append(f'- [{meta[page]["zh"][0]}]({url(page,"zh")}): {meta[page]["zh"][1]}')
llms+=['','## English']
for page in indexable:llms.append(f'- [{meta[page]["en"][0]}]({url(page,"en")}): {meta[page]["en"][1]}')
llms+=['','This file is a supplementary website index. It does not declare eligibility for or guarantee AI search inclusion.']
(DIST/'llms.txt').write_text('\n'.join(llms)+'\n')
print('Built',len(site_paths)*2,'HTML routes;',len(indexable)*2,'sitemap entries; 31 FAQs per language.')
