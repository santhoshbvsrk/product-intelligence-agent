"""Build the static product learning site from public news RSS."""
import json, os, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from html.parser import HTMLParser

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'_site'
QUERIES=['"product management"','"product manager"','"product owner"','"product discovery"','"product strategy"','"product roadmap"']
PHRASES=['product management','product manager','product owner','product discovery','product strategy','product roadmap','product ownership','product managers','product owners']

class Text(HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]
    def handle_data(self,d): self.parts.append(d)

def plain(s):
    p=Text()
    try: p.feed(s or '')
    except Exception: pass
    return ' '.join(' '.join(p.parts).split())

GUIDES=[
 (['discovery','research','interview','customer'],'Product discovery',
  'Discovery tests assumptions about customer problems before a team commits to building a solution.',
  'A grocery app sees shoppers abandon baskets. The team interviews shoppers, tests a delivery estimate prototype and measures checkout completion.',
  ['Identify the customer problem','Test the riskiest assumption','Measure the result']),
 (['owner','backlog','scrum','sprint','agile'],'Product ownership',
  'A Product Owner orders the backlog to maximize product value and keeps the Product Goal clear.',
  'A payments team compares a broken checkout with a new dashboard. The owner prioritizes the checkout fix and tracks failed payments.',
  ['Clarify the Product Goal','Order work by value and urgency','Inspect results with the team']),
 (['ai','artificial intelligence','llm','agent'],'AI product management',
  'An AI product needs a clear user problem, representative evaluation examples and a way to handle errors.',
  'A support tool summarizes tickets. A PM compares summaries with original tickets, tracks factual errors and lets staff correct them.',
  ['Define the user problem','Evaluate representative examples','Monitor quality in use']),
 (['roadmap','strategy','vision'],'Product strategy',
  'A product strategy connects a target customer, their problem and a differentiated approach to measurable outcomes.',
  'A subscription app targets new users who struggle with setup. The team tests a shorter onboarding flow and measures activation.',
  ['Choose a customer segment','Define an outcome and approach','Review evidence and adapt']),
 (['metric','analytics','growth','retention','experiment'],'Product measurement',
  'Product metrics help teams judge whether a change improved an outcome. Experiments compare results against a baseline.',
  'A music app tests a new welcome flow with a small group and compares first-week activation with the existing flow.',
  ['Choose a meaningful metric','Compare with a baseline','Check for unintended effects']),
 ([], 'Product practice',
  'Product work connects customer needs, business goals and evidence. Review the linked source for its specific claims.',
  'A booking app receives complaints about confusing dates. The PM observes users, tests a clearer calendar and measures booking completion.',
  ['Identify the problem','Test a small change','Measure and adjust'])
]

def guide(title):
    words=set(re.findall(r'[a-z]+',title.lower()))
    for terms,concept,explanation,example,steps in GUIDES:
        if not terms or any(t in words if ' ' not in t else t in title.lower() for t in terms):
            return dict(concept=concept,explanation=explanation,example=example,steps=steps,
              exercise='Pick a product you use. Identify one customer problem, a testable assumption and a metric that would show improvement.')
    raise ValueError('No guide')

def collect():
    items=[]; errors=[]
    for query in QUERIES:
        url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':query+' when:7d','hl':'en-US','gl':'US','ceid':'US:en'})
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'ProductIntelligenceReader/1.0'})
            with urllib.request.urlopen(req,timeout=25) as r: data=r.read(4000000)
            for item in ET.fromstring(data).findall('.//item')[:20]:
                title=plain(item.findtext('title')); link=item.findtext('link') or ''
                if not title or not link.startswith('https://'): continue
                headline=title.lower().rsplit(' - ',1)[0]
                if not any(term in headline for term in PHRASES): continue
                if any(term in headline for term in ['promo code','discount code','coupon','hiring now','form 4','gross margins','appoints',' hires ',' taps ','buyback']): continue
                source=plain(item.findtext('source')) or 'News'
                try: date=parsedate_to_datetime(item.findtext('pubDate')).astimezone(timezone.utc).isoformat()
                except Exception: date=''
                excerpt=plain(item.findtext('description'))
                gist=excerpt.split(' … ')[0][:360] if excerpt else title
                if gist.lower().startswith(title.lower()): gist=title+' — coverage from '+source+'. Read the source for details.'
                items.append(dict(title=title,url=link,source=source,published=date,gist=gist,guide=guide(title)))
        except Exception as e: errors.append(query+': '+str(e))
    seen=set(); result=[]
    for item in sorted(items,key=lambda x:x['published'],reverse=True):
        key=re.sub(r'\W+',' ',item['title'].lower().rsplit(' - ',1)[0]).strip()
        if key in seen: continue
        seen.add(key); result.append(item)
        if len(result)==10: break
    posts=ROOT/'posts.json'
    if posts.exists():
        for post in json.loads(posts.read_text()):
            if post.get('title') and str(post.get('url','')).startswith('https://') and post.get('gist'):
                result.append(dict(title=post['title'],url=post['url'],source='User supplied',published=post.get('published',''),gist=post['gist'],guide=guide(post['title'])))
    return result,errors

def main():
    items,errors=collect()
    if not items:
        old=ROOT/'briefing.json'
        if old.exists(): items=json.loads(old.read_text()).get('topics',[])
    if not items: raise SystemExit('No news available; leaving the previous deployment unchanged. '+str(errors))
    OUT.mkdir(exist_ok=True)
    for name in ['index.html','style.css','site.js']:
        (OUT/name).write_text((ROOT/name).read_text())
    data=dict(updated=datetime.now(timezone.utc).isoformat(),topics=items,partial=bool(errors))
    (OUT/'data.js').write_text('window.BRIEFING = '+json.dumps(data,ensure_ascii=True)+';')
    (OUT/'.nojekyll').touch()
    print('Built',len(items),'topics; feed errors:',len(errors))

if __name__=='__main__': main()
