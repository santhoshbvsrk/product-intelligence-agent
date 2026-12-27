"""Build a product-management focused static briefing."""
import json, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from difflib import SequenceMatcher
from pathlib import Path
from html.parser import HTMLParser

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'_site'
QUERIES=['"product management" skills','"product manager" role','"product owner" backlog','"product discovery" research','"product management" AI','"product roadmap" outcomes']
FEEDS=[('Product Talk','https://www.producttalk.org/feed/'),('SVPG','https://www.svpg.com/feed/'),('Mind the Product','https://www.mindtheproduct.com/feed/')]
ROLE=re.compile(r'\bproduct (management|managers?|owners?|ownership|discovery|strategy|roadmaps?)\b',re.I)
PRACTICE=re.compile(r'\b(skills?|roles?|careers?|responsibilit(?:y|ies)|leadership|teams?|frameworks?|prioriti[sz](?:ation|ing|e)|backlogs?|scrum|agile|discovery|research|interviews?|outcomes?|roadmaps?|strateg(?:y|ies)|metrics?|experiments?|stakeholders?|value|hiring|delivery|ai|training|coaching|decisions?)\b',re.I)
EXCLUDE=re.compile(r'\b(vehicles?|automotive|automakers?|cars?|trucks?|suvs?|sedans?|motorcycles?|jeep|toyota|volkswagen|tesla|ford|bmw|hyundai|iphone|smartphones?|mobiles?|phones?|handsets?|tablets?|ipads?|android|samsung|xiaomi|oneplus|pixel|gadgets?|laptops?|headphones?|earbuds?|wearables?|specs|leaks?|rumou?rs?|unboxing|promo|coupons?|discounts?|stock|shares|margins|buyback)\b',re.I)

def relevance(title,specialist=False):
    h=title.lower().rsplit(' - ',1)[0]
    if EXCLUDE.search(h): return 0
    if any(x in h for x in ['appoints',' hires ',' taps ','form 4','price in india','release date','launches','unveils',' buys ','acquires','acquisition','merger','m&a','earnings','salary','job opening']): return 0
    role=bool(ROLE.search(h)); practice=bool(PRACTICE.search(h))
    if specialist:
        relevant=role or bool(re.search(r'\b(product|discovery|experiment(?:s|ation|ing)?|backlog|roadmap|outcomes?|prioriti[sz]ation|customer research)\b',h))
        return 3+int(role)+int(practice) if relevant else 0
    return 4 if role and practice else 0

class Text(HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]
    def handle_data(self,d): self.parts.append(d)

def plain(s):
    p=Text()
    try: p.feed(s or '')
    except Exception: pass
    return ' '.join(' '.join(p.parts).split())

GUIDES=[
 (['discovery','research','interview','customer'],'Product discovery','Discovery tests assumptions about customer problems before a team commits to building a solution.','A grocery app sees shoppers abandon baskets. The team interviews shoppers, tests a delivery estimate prototype and measures checkout completion.',['Identify the customer problem','Test the riskiest assumption','Measure the result']),
 (['owner','backlog','scrum','sprint','agile'],'Product ownership','A Product Owner orders the backlog to maximize product value and keeps the Product Goal clear.','A payments team compares a broken checkout with a new dashboard. The owner prioritizes the checkout fix and tracks failed payments.',['Clarify the Product Goal','Order work by value and urgency','Inspect results with the team']),
 (['ai','artificial intelligence','llm','agent'],'AI product management','An AI product needs a clear user problem, representative evaluation examples and a way to handle errors.','A support tool summarizes tickets. A PM compares summaries with original tickets, tracks errors and lets staff correct them.',['Define the user problem','Evaluate representative examples','Monitor quality in use']),
 (['roadmap','strategy','vision','model'],'Product strategy','A product strategy connects a target customer, their problem and a differentiated approach to measurable outcomes.','A subscription app targets new users who struggle with setup. The team tests shorter onboarding and measures activation.',['Choose a customer segment','Define an outcome and approach','Review evidence and adapt']),
 (['metric','analytics','growth','retention','experiment'],'Product measurement','Product metrics help teams judge whether a change improved an outcome. Experiments compare results against a baseline.','A booking app tests a clearer calendar and compares completed bookings with the existing flow.',['Choose a meaningful metric','Compare with a baseline','Check for unintended effects']),
 ([], 'Product practice','Product work connects customer needs, business goals and evidence. Review the linked source for its specific claims.','A team observes customers struggling with a booking form, tests a clearer form and measures completion.',['Identify the problem','Test a small change','Measure and adjust'])]

def guide(title):
    words=set(re.findall(r'[a-z]+',title.lower()))
    for terms,concept,explanation,example,steps in GUIDES:
        if not terms or any(t in words if ' ' not in t else t in title.lower() for t in terms):
            return dict(concept=concept,explanation=explanation,example=example,steps=steps,exercise='Pick a product you use. Identify one customer problem, a testable assumption and a metric that would show improvement.')

def collect():
    items=[]; errors=[]
    feeds=[('Google News','https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+' when:14d','hl':'en-US','gl':'US','ceid':'US:en'}),False) for q in QUERIES]
    feeds += [(name,url,True) for name,url in FEEDS]
    for label,url,specialist in feeds:
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'ProductIntelligenceReader/1.0'})
            with urllib.request.urlopen(req,timeout=20) as r: data=r.read(4000000)
            for item in ET.fromstring(data).findall('.//item')[:25]:
                title=plain(item.findtext('title')); link=item.findtext('link') or ''
                if not title or not link.startswith('https://'): continue
                score=relevance(title,specialist)
                if not score: continue
                source=plain(item.findtext('source')) or label
                try: date=parsedate_to_datetime(item.findtext('pubDate')).astimezone(timezone.utc).isoformat()
                except Exception: date=''
                if not date or datetime.fromisoformat(date)<datetime.now(timezone.utc)-timedelta(days=45 if specialist else 14): continue
                excerpt=plain(item.findtext('description'))
                gist=excerpt.split(' … ')[0][:360] if excerpt else title
                if gist.lower().startswith(title.lower()): gist=title+' — '+source+'. Read the source for details.'
                items.append((score,dict(title=title,url=link,source=source,published=date,gist=gist,guide=guide(title))))
        except Exception as e: errors.append(label+': '+str(e))
    seen=set(); result=[]; titles=[]
    for score,item in sorted(items,key=lambda pair:(pair[1]['published'][:10],pair[0]),reverse=True):
        key=re.sub(r'\W+',' ',item['title'].lower().rsplit(' - ',1)[0]).strip()
        normalized=re.sub(r'^discussion guide:?\s*','',key)
        if key in seen or any(SequenceMatcher(None,normalized,old).ratio()>0.78 for old in titles): continue
        seen.add(key); titles.append(normalized); result.append(item)
        if len(result)==10: break
    posts=ROOT/'posts.json'
    if posts.exists():
        for post in json.loads(posts.read_text()):
            if post.get('title') and str(post.get('url','')).startswith('https://') and post.get('gist') and relevance(post['title'],True):
                result.append(dict(title=post['title'],url=post['url'],source='User supplied',published=post.get('published',''),gist=post['gist'],guide=guide(post['title'])))
    return result,errors

def main():
    items,errors=collect()
    if not items:
        old=ROOT/'briefing.json'
        if old.exists(): items=[t for t in json.loads(old.read_text()).get('topics',[]) if relevance(t['title'],t.get('source') in {n for n,_ in FEEDS})]
    OUT.mkdir(exist_ok=True)
    for name in ['index.html','style.css','site.js']: (OUT/name).write_text((ROOT/name).read_text())
    data=dict(updated=datetime.now(timezone.utc).isoformat(),topics=items,partial=bool(errors))
    (OUT/'data.js').write_text('window.BRIEFING = '+json.dumps(data,ensure_ascii=True)+';')
    (OUT/'.nojekyll').touch()
    print('Built',len(items),'topics; feed errors:',len(errors))

if __name__=='__main__': main()
