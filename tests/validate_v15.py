from pathlib import Path
from lxml import html, etree
from PIL import Image
from urllib.parse import urlparse
import json,re
root=Path('dist');base='https://zlss-esg-expert-platform.zlss20240168.chatgpt.site'
docs={}
for p in root.rglob('index.html'):
 route='/' if p.parent==root else '/'+p.parent.relative_to(root).as_posix()+'/'
 docs[route]=html.parse(str(p)).getroot()
errors=[]
def chk(test,msg):
 if not test:errors.append(msg)
for r,d in docs.items():
 lang='en' if r.startswith('/en/') else 'zh-Hant'
 locale='en' if lang=='en' else 'zh'
 chk(d.get('lang')==lang,(r,'lang'))
 chk(len(d.xpath('//h1'))==1,(r,'one h1'))
 chk(len(d.xpath('//title'))==1 and len(d.xpath('//meta[@name="description"]'))==1,(r,'metadata'))
 chk(d.xpath('//link[@rel="canonical"]/@href')==[base+r],(r,'canonical'))
 alt={e.get('hreflang'):urlparse(e.get('href')).path for e in d.xpath('//link[@rel="alternate"]')}
 chk(set(alt)=={'zh-Hant','en','x-default'} and all(p in docs for p in alt.values()),(r,'hreflang'))
 if all(p in docs for p in alt.values()):
  for p in set(alt.values()):
   paired={e.get('hreflang'):urlparse(e.get('href')).path for e in docs[p].xpath('//link[@rel="alternate"]')}
   chk(alt==paired,(r,'hreflang reciprocal'))
 chk(d.xpath('//meta[@property="og:image"]/@content')==[base+'/assets/share-'+locale+'.png'],(r,'share image'))
 chk(d.xpath('//meta[@name="twitter:card"]/@content')==['summary_large_image'],(r,'twitter card'))
 chk(d.xpath('//link[@rel="icon"]/@href')==['/favicon.ico'],(r,'favicon'))
 chk(bool(d.xpath('//nav[@aria-label]')) and bool(d.xpath('//a[@class="skip-link" and @href="#main-content"]')) and bool(d.xpath('//main[@id="main-content"]')),(r,'accessibility'))
 for a in d.xpath('//a[@href]'):
  h=urlparse(a.get('href'))
  if h.path.startswith('/') and not h.netloc:
   chk(h.path in docs or (root/h.path.lstrip('/')).is_file(),(r,'link',h.path))
   if h.fragment and h.path in docs:chk(bool(docs[h.path].xpath('//*[@id=$frag]',frag=h.fragment)),(r,'anchor',a.get('href')))
  if not h.path and h.fragment:chk(bool(d.xpath('//*[@id=$frag]',frag=h.fragment)),(r,'fragment',h.fragment))
 for image in d.xpath('//img'):chk(image.get('alt') is not None,(r,'image alt'))
 for schema in d.xpath('//script[@type="application/ld+json"]/text()'):
  try:chk(json.loads(schema)['@context']=='https://schema.org',(r,'schema'))
  except Exception:errors.append((r,'invalid JSON-LD'))
 for target in ('privacy','terms'):
  chk(bool(d.xpath('//footer//a[@href=$path]',path=('/en/' if lang=='en' else '/')+target+'/')),(r,'footer policy'))
 if r.endswith('/inquiry/'):
  plan=d.xpath('//select[@id="booking-plan"]/option')
  chk(len(plan)==4 and plan[0].get('selected') is not None and plan[0].get('disabled') is not None,(r,'plan count/default'))
  chk(d.xpath('//form/@action')==['https://formsubmit.co/zlss20240168@gmail.com'],(r,'form endpoint'))
  chk(len(d.xpath('//label[@class="booking-consent"]//input[@required]'))==1,(r,'consent'))
  chk(len(d.xpath('//label[@class="booking-consent"]//a'))==1 and len(d.xpath('//*[@data-clear-referral]'))==1,(r,'privacy/clear'))
 if r in ('/','/en/'):
  ids=[re.search('shorts/([\\w-]+)',x.get('href')).group(1) for x in d.xpath('//a[contains(@href,"youtube.com/shorts/")]')]
  chk(ids==['cYRTt4Xi7m0','wmWwgB4k-SA','x_O6fHDfh00'],(r,'video ids'))
  chk(len(d.xpath('//iframe'))==1,(r,'iframe count'))
  chk(len(d.xpath('//*[@id="featured"]//details'))==6,(r,'six featured'))
  chk(all(not re.match(r'^A\\d+\\.',t) for t in d.xpath('//*[@id="featured"]//summary/text()')),(r,'featured no ids'))
  chk(bool(d.xpath('//main//a[contains(@href,"#svc-customer-carbon") and starts-with(normalize-space(.),"03")]')),(r,'customer carbon anchor'))
 if r.endswith('/faqs/'):chk(len(d.xpath('//*[@id="faq-list"]//details'))==31,(r,'31 FAQs'))
 if lang=='en':
  for e in d.xpath('//main//text()[not(ancestor::script)]'):
   # Brand legal identity is deliberately bilingual in policies, not untranslated UI.
   chk(not re.search('[\\u3400-\\u9fff]',e.replace('智理科服','')),(r,'visible untranslated text',e[:100]))
 chk('四五十萬' not in d.xpath('//main')[0].text_content(),(r,'unverified market comparison'))
sitemap=etree.parse(str(root/'sitemap.xml'));urls=sitemap.xpath('//*[local-name()="loc"]/text()')
chk(len(docs)==36 and len(urls)==32 and len(set(urls))==32,'route counts')
chk(all('/404/' not in u and '/submitted/' not in u and urlparse(u).path in docs for u in urls),'indexable URLs')
for f in ('share-zh.png','share-en.png'):
 chk(Image.open(root/'assets'/f).size==(1200,630),(f,'share size'))
chk(Image.open(root/'apple-touch-icon.png').size==(180,180),'apple icon')
chk(Image.open(root/'favicon.ico').format=='ICO','ICO')
chk((root/'404.html').exists() and (root/'en/404.html').exists(),'404 fallbacks')
print('Routes:',len(docs),'| Sitemap:',len(urls),'| FAQ: 31 × 2 | Tests with errors:',len(errors))
for item in errors:print(item)
raise SystemExit(bool(errors))
