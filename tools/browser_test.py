"""Local Playwright QA with no outbound network or real form deliveries."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import urlsplit,unquote,parse_qs
from lxml import html
import shutil, datetime
root=Path('dist')
pages={}
for p in sorted(root.rglob('*.html')):
    d=html.fromstring(p.read_text())
    hero=next((a.get('class') for a in d.find('.//h1').iterancestors() if 'hero' in a.get('class','') and 'inner' not in a.get('class','') and 'content' not in a.get('class','')),None)
    key=(p.parts[1],hero,tuple(d.xpath('//form/@name')),d.find('.//body').get('class'),tuple(d.xpath('//link[@rel="stylesheet"]/@href')))
    pages.setdefault(key,'/'+str(p.relative_to(root)).removesuffix('index.html'))
paths=sorted(set(pages.values())|{'/accommodation/stays/modern-apartment-westward-ho/','/accommodation/kingsbridge-south-hams/','/guides/fistral/','/guides/saunton/','/accommodation/dog-friendly/','/accommodation/spa-hotels/','/accommodation/fistral-beach/','/surf-lessons/fistral/','/guides/towan-newquay/','/guides/broad-haven/','/accommodation/newquay/','/surf-hire/westward-ho/','/list-your-school/'})
blocked_stays = frozenset({
    '/accommodation/stays/emmaus-guest-house/',
    '/accommodation/stays/carrick-dhu-holiday-park/',
})
errors=[]
posts=[]
tested=set()
def handle(route):
    req=route.request
    u=urlsplit(req.url)
    if u.netloc!='local.test': return route.abort()
    if req.method=='POST':
        posts.append(parse_qs(req.post_data or '').get('form-name',[''])[0])
        return route.fulfill(status=200,body='{}',content_type='application/json')
    p=root/unquote(u.path.lstrip('/'))
    if p.is_dir():p=p/'index.html'
    if not p.exists():
        if u.path in blocked_stays:
            return route.fulfill(status=404,path=root/'404.html')
        errors.append((path,'missing',str(p)))
        return route.fulfill(status=404)
    route.fulfill(path=p)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    for w in (390,1280):
        page=b.new_page(viewport={'width':w,'height':844})
        page.route('**/*',handle)
        page.on('pageerror',lambda e:errors.append((path,str(e)[:90])))
        for path in sorted(blocked_stays):
            response = page.goto('http://local.test'+path,wait_until='load')
            if response is None or response.status != 404:
                errors.append((w,path,'operator opt-out must return 404'))
        for path in paths:
            page.goto('http://local.test'+path,wait_until='load')
            issues=page.evaluate('''() => {
              const h=document.querySelector('h1'), result=[];
              if(!h) return ['missing h1'];
              const box=h.getBoundingClientRect();
              const hero=h.closest('.dg-hero,.accommodation-hero,.food-hero,.photo-hero,.school-hero,.lesson-hero,.destination-hero,.area-hero,.hire-hero,.home-hero,.simple-hero-image,.sfc-hero,header.hero');
              if(document.documentElement.scrollWidth>innerWidth+1) result.push('overflow');
              if(!getComputedStyle(h).fontFamily.includes("Instrument Serif"))result.push("heading font");
              if(!getComputedStyle(document.body).fontFamily.includes("Space Grotesk"))result.push("body font");
              if(['/guides/fistral/','/guides/towan-newquay/','/surf-lessons/fistral/'].includes(location.pathname)){
                if(document.querySelector('.dg-nav,.dg-jump,.dg-hero-intro,.dg-hero-actions'))result.push('legacy header ui');
                if(document.body.innerText.includes('Compare schools'))result.push('compare schools');
                const h2=document.querySelector('.section-head h2');
                if(h2){const s=getComputedStyle(h2);if(s.fontFamily.includes('Instrument Serif')||s.textTransform!=='uppercase')result.push('section heading style')}
                const card=document.querySelector('.listing-card');
                if(card&&parseFloat(getComputedStyle(card).borderRadius)<13)result.push('card radius');
              }
              if(!box.width || box.right>innerWidth+1)result.push('title');
              if(hero){
                const r=hero.getBoundingClientRect(),loc=hero.querySelector('.sb-hero-address,.property-hero-address,.hero-location');
                // Business listing has its own approved, taller sales hero.
                const expectedHeight = hero.classList.contains('business-listing-hero')
                  ? (innerWidth<=700?380:Math.min(540,Math.max(360,innerWidth*.44)))
                  : (innerWidth<700?250:340);
                if(Math.abs(r.height-expectedHeight)>1)result.push('hero '+r.height);
                if(box.top<r.top-1||box.bottom>r.bottom+1)result.push('clipped');
                if(loc&&(!loc.offsetHeight||loc.getBoundingClientRect().bottom>r.bottom+1))result.push('location');
              }
              if(!document.querySelector('a[href="#main"]')||!document.querySelector('main#main'))result.push('skip');
              if([...document.images].some(i=>i.src.startsWith(location.origin+'/')&&i.complete&&!i.naturalWidth))result.push('image');
              return result
            }''')
            if path=='/explore.html' and not page.locator('.surf-marker').count():issues.append('map markers')
            if path=='/list-your-school/' and r'\n' in page.locator('body').inner_text():issues.append('escaped line break')
            if issues:errors.append((w,path,issues))
            for form in page.locator('form[data-netlify]:not([name="site-activity"])').all():
                name=form.get_attribute('name')
                if (w,name) in tested:continue
                posts.clear()
                valid=form.evaluate('''(form,dates)=>{
                  let i=0;
                  for(const e of form.elements){
                    if(e.type==='hidden'||e.name==='bot-field'||!e.name||e.disabled)continue;
                    if(e.type==='checkbox'||e.type==='radio')e.checked=true;
                    else if(e.tagName==='SELECT'){const o=[...e.options].find(x=>x.value&&!x.disabled);if(o)e.value=o.value}
                    else if(e.type==='date')e.value=dates[i++%2];
                    else if(e.type==='number')e.value=e.min||'2';
                    else if(e.type==='email')e.value='qa@example.invalid';
                    else if(e.type==='tel')e.value='07700900000';
                    else if(['text','textarea','search'].includes(e.type))e.value='Local test enquiry only';
                    e.dispatchEvent(new Event('change',{bubbles:true}))
                  }
                  return [...form.elements].filter(e=>!e.checkValidity()).map(e=>e.name)
                }''',[(datetime.date.today()+datetime.timedelta(days=n)).isoformat() for n in (20,24)])
                if valid: errors.append((name,valid));continue
                form.evaluate('f=>f.requestSubmit()')
                page.wait_for_timeout(180)
                if name in posts:tested.add((w,name))
                else:errors.append((name,path,'no post'))
        page.close()
    b.close()
print(len(paths)*2,'renders',len(tested),'form cases',len(errors),'issues')
for error in errors:print(error)
if len(tested)!=20:errors.append('missing form coverage')
if errors:raise SystemExit(1)
