from pathlib import Path
from string import Template
import json, html

ROOT=Path(__file__).parent; SITE=ROOT/'site'; SRC=ROOT/'source'
p=json.loads((SITE/'data/profile.json').read_text(encoding='utf-8')); e=html.escape
values={k.upper():e(str(v)) for k,v in p.items() if isinstance(v,str)}
values.update({'SCHOOL_MAJOR':e(p['schoolMajor']),'PROJECT_DESCRIPTION':e(p['project']['description']),'PROJECT_URL':e(p['project']['url'])})
values['SKILL_PILLS']=''.join(f'<div class="group flex items-center gap-x-1.5 px-3 py-1.5 rounded-full border border-border hover:bg-foreground/4 cursor-default transition-all duration-200"><span>{e(skill)}</span></div>' for skill in p['skills'])
projects=p['projects']
notes=json.loads((SITE/'data/project-notes.json').read_text(encoding='utf-8'))
translations=json.loads((SITE/'data/locales-id.json').read_text(encoding='utf-8'))
for note in notes.values():
 for field in ['story','focus','statusText']:
  translations[note[field]['en']]=note[field]['id']
 for group in note.get('progress',{}).values():
  translations.update(zip(group['en'],group['id']))
 if 'caseStudy' in note:
  for item in note['caseStudy']:
   translations[item['title']['en']] = item['title']['id']
   translations[item['badge']['en']] = item['badge']['id']
   translations[item['problem']['en']] = item['problem']['id']
   translations[item['solution']['en']] = item['solution']['id']

translations['Engineering Case Study & Technical Solutions'] = 'Studi Kasus Rekayasa & Solusi Teknis'
translations['Architectural challenges and low-level solutions solved during the v2.3.0 production cycle.'] = 'Tantangan arsitektur dan solusi tingkat rendah yang diselesaikan pada siklus rilis v2.3.0.'
translations['Challenge:'] = 'Tantangan:'
translations['Solution:'] = 'Solusi:'
translations['Download HiFi v2.3.0'] = 'Unduh HiFi v2.3.0'
translations['A high-performance, ad-free native music player for Android and Windows built with Kotlin Multiplatform and libmpv.'] = 'Pemutar musik lintas platform native berkinerja tinggi, bebas iklan, dan ramah privasi untuk Android dan Windows yang dibangun dengan Kotlin Multiplatform dan libmpv.'
translations['Ad-free streaming with background playback and Android Auto support'] = 'Streaming tanpa iklan dengan pemutaran latar belakang dan dukungan Android Auto'
translations['Syllable-level real-time synced lyrics and multi-language translation'] = 'Sinkronisasi lirik kata-demi-kata real-time dan terjemahan multi-bahasa'
translations['Dual-engine audio: AndroidX Media3 (ExoPlayer) & native libmpv-2 C/C++ engine'] = 'Dual-engine audio: AndroidX Media3 (ExoPlayer) & mesin native C/C++ libmpv-2'
translations['10-band parametric equalizer, bass booster, and Spotify Canvas loop'] = 'Equalizer parametrik 10-band, bass booster, dan animasi loop Spotify Canvas'
translations['Smart chunked offline audio caching with LRU retention policy'] = 'Smart chunked offline audio caching dengan kebijakan retensi memori LRU'
translations['100% privacy: zero analytics, zero trackers, open-source under GPL-3.0'] = '100% privasi: tanpa analitik, tanpa pelacak pihak ketiga, open-source berlisensi GPL-3.0'
translations['Available for download. Official Windows installer (Inno Setup) and Android APKs are published on GitHub Releases under GPL-3.0.'] = 'Tersedia untuk diunduh. Installer resmi Windows (Inno Setup) dan APK Android telah diterbitkan di GitHub Releases berlisensi GPL-3.0.'
translations['Building a native, lightweight, and privacy-focused cross-platform music player that replaces heavy Electron and ad-filled apps.'] = 'Membangun pemutar musik lintas platform yang native, ringan, dan ramah privasi sebagai alternatif aplikasi Electron yang berat dan sarat iklan.'
translations['Music · Cross-Platform'] = 'Musik · Lintas Platform'
translations['Android · Windows'] = 'Android · Windows'
translations['Mobile Interface Showcase'] = 'Galeri Antarmuka Aplikasi Mobile'
translations['A look inside the HiFi v2.3.0 mobile experience.'] = 'Tangkapan layar antarmuka pengalaman pengguna pada HiFi v2.3.0.'
translations['Official feature graphic and mobile app interface screenshots for HiFi v2.3.0.'] = 'Visual banner resmi dan tangkapan layar antarmuka aplikasi mobile untuk HiFi v2.3.0.'

(SITE/'js/i18n-strings.js').write_text('export const strings = '+json.dumps(translations,ensure_ascii=False,indent=2)+';\n', encoding='utf-8')

def fragment(name, data):
 return Template((SRC/'pages'/f'{name}.html').read_text(encoding='utf-8')).substitute(data)
def project_values(project):
 v=values.copy()
 for key,value in project.items():
  if isinstance(value,str):v['PROJECT_'+key.upper()]=e(value)
 v['PROJECT_URL']=e(project.get('url') or '')
 v['PROJECT_STATUS_CODE']=project['status']
 v['PROJECT_STATUS']='Available' if project['status']=='available' else 'In development'
 v['PROJECT_FILTERS']=' '.join(project['filters'])
 v['PROJECT_FEATURES']='\n'.join('• '+e(f) for f in project['features'])
 v['FEATURES_HEADING']='Key Features' if project['status']=='available' else 'Features in Development'
 v['FEATURE_ITEMS']=''.join('<li>'+e(item)+'</li>' for item in project['features'])
 v['PROJECT_ACTION_LABEL']=e(project.get('actionLabel') or f"Open {project['title']}")
 v['PROJECT_ACTION']=fragment('project-action',v) if project.get('url') else '<span class="inline-flex items-center gap-x-2 px-6 py-3 rounded-full border border-border text-muted text-[11px] font-bold">Not released yet</span>'
 note=notes.get(project['slug'],{})
 v['PROJECT_STORY']=e(note.get('story',{}).get('en',''))
 v['PROJECT_FOCUS']=e(note.get('focus',{}).get('en',''))
 v['PROJECT_STATUSTEXT']=e(note.get('statusText',{}).get('en',project['access']))
 v['PROJECT_PENDING']=''
 if 'progress' in note:
  for key in ['implemented','unverified']:
   v['PROGRESS_'+key.upper()]=''.join('<li>'+e(item)+'</li>' for item in note['progress'][key]['en'])
  v['PROJECT_PENDING']='<h3 class="text-xs font-bold text-foreground">Still to Build or Validate</h3><ul class="pf-progress-list">'+v['PROGRESS_UNVERIFIED']+'</ul>'
 
 case_study = note.get('caseStudy')
 if case_study:
  cs_cards = []
  for item in case_study:
   t = e(item['title']['en'])
   b = e(item['badge']['en'])
   p_text = e(item['problem']['en'])
   s_text = e(item['solution']['en'])
   cs_cards.append(f'''<div class="pf-casestudy-card">
    <div class="space-y-2">
      <div class="pf-casestudy-header">
        <h3 class="font-bold text-foreground text-sm leading-snug">{t}</h3>
        <span class="pf-casestudy-badge">{b}</span>
      </div>
      <p class="pf-casestudy-text"><strong class="text-foreground font-semibold">Challenge:</strong> {p_text}</p>
    </div>
    <div class="pt-2 border-t border-border/40">
      <p class="pf-casestudy-text"><strong class="text-foreground font-semibold">Solution:</strong> {s_text}</p>
    </div>
  </div>''')
  v['PROJECT_CASE_STUDY'] = f'''<hr class="border-border/60 animate-blur-reveal delay-300"/>
  <section class="w-full space-y-5 animate-blur-reveal delay-350 text-sm leading-relaxed text-muted pt-2">
    <div class="space-y-1">
      <h2 class="text-xs font-bold text-foreground uppercase tracking-widest">Engineering Case Study & Technical Solutions</h2>
      <p class="text-xs text-muted">Architectural challenges and low-level solutions solved during the v2.3.0 production cycle.</p>
    </div>
    <div class="pf-casestudy-grid">
      {''.join(cs_cards)}
    </div>
  </section>'''
 else:
  v['PROJECT_CASE_STUDY'] = ''

 screenshots = project.get('screenshots')
 if screenshots:
  sc_items = []
  for sc in screenshots:
   src_url = e(sc['src'])
   sc_title = e(sc.get('title', ''))
   sc_items.append(f'''<div class="pf-screenshot-item">
    <img src="{src_url}" alt="{sc_title}" loading="lazy" decoding="async"/>
   </div>''')
  v['PROJECT_SCREENSHOTS'] = f'''<hr class="border-border/60 animate-blur-reveal delay-300"/>
  <section class="w-full space-y-4 animate-blur-reveal delay-350 text-sm leading-relaxed text-muted pt-2">
    <div class="space-y-1">
      <h2 class="text-xs font-bold text-foreground uppercase tracking-widest">Mobile Interface Showcase</h2>
      <p class="text-xs text-muted">A look inside the HiFi v2.3.0 mobile experience.</p>
    </div>
    <div class="pf-screenshots-scroll">
      {''.join(sc_items)}
    </div>
  </section>'''
 else:
  v['PROJECT_SCREENSHOTS'] = ''
 v['PROJECT_DEMO']='' 
 demo=project.get('demo')
 if demo and demo.get('provider')=='local':
  v['DEMO_SRC']=e(demo['src'])
  v['DEMO_VIEW_URL']=e(demo['url'])
  v['PROJECT_DEMO']=fragment('project-demo',v)
 slides=[];buttons=[]
 for i,image in enumerate(project['gallery']):
  g={'GALLERY_IMAGE':e(image),'GALLERY_ALT':e(project['title']+' — '+project['visualNote']),'GALLERY_INDEX':i,'GALLERY_NUMBER':i+1,'GALLERY_PRESSED':str(i==0).lower()}
  slides.append(fragment('gallery-slide',g))
  if len(project['gallery'])>1:buttons.append(fragment('gallery-button',g))
 v['GALLERY_SLIDES']=''.join(slides);v['GALLERY_BUTTONS']=''.join(buttons)
 return v
values['PROJECT_CARDS']=''.join(fragment('project-card',project_values(project)) for project in projects)
for i,project in enumerate(x for x in projects if x.get('featured')):
 for key in ['slug','title','thumbnail']:values[f'FEATURED_{i}_{key.upper()}']=e(project[key])
values['CV_DOWNLOADS']=fragment('cv-downloads',values)
experience_items=[]
for item in p.get('experience',[]):
 bullets=''.join('<li>'+e(x)+'</li>' for x in item['details'])
 experience_items.append('<article class="space-y-3"><h3 class="text-sm font-bold text-foreground">'+e(item['role'])+'</h3><p class="text-sm text-foreground">'+e(item['organization'])+'</p><p class="text-xs text-muted">'+e(item['period'])+'</p><ul class="pf-progress-list text-sm leading-relaxed text-muted">'+bullets+'</ul></article>')
values['EXPERIENCE_ITEMS']=''.join(experience_items)
values['EXPERIENCE_SECTION']=fragment('experience',values) if experience_items else ''
runtime=(SRC/'astro-runtime.html').read_text(encoding='utf-8')
contact=Template((SRC/'contact.html').read_text(encoding='utf-8')).substitute(values)
def render(page,path,title,desc,page_values=None):
 content=(SRC/'chat-island.html').read_text(encoding='utf-8') if page=='chat' else Template((SRC/'pages'/f'{page}.html').read_text(encoding='utf-8')).substitute(page_values or values)
 person={'@context':'https://schema.org','@type':'Person','name':p['name'],'email':p['email'],'sameAs':[p['instagram']],'alumniOf':{'@type':'EducationalOrganization','name':p['school']},'affiliation':{'@type':'CollegeOrUniversity','name':p['university']}}
 canonical=f"https://syafril.my.id/{path + ('/' if path else '')}"
 keywords='Moch. Syafril Ramadhani, Syafril Ramadhani, Syafril, safe_rill, saferill, Portfolio, Web Developer, Android Developer, UNU Yogyakarta, Akuntansi, Multimedia, Coda, TempMail Pro, HiFi, SafeVideos'
 head=f'''<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="keywords" content="{e(keywords)}"><meta name="author" content="{e(p['name'])}"><meta name="theme-color" content="#ececea"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="canonical" href="{canonical}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="en_US"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="Syafril — Portfolio"><meta property="og:image" content="/images/syafril-portrait.webp"><meta name="twitter:card" content="summary_large_image"><link rel="stylesheet" href="/assets/7a779bf34a7f.css"><link rel="stylesheet" href="/_astro/Layout.BZ1HocBq.css"><link rel="stylesheet" href="/portfolio.css?v=cv2"><meta name="astro-view-transitions-enabled" content="true"><meta name="astro-view-transitions-fallback" content="animate"><script type="module" src="/_astro/ClientRouter.astro_astro_type_script_index_0_lang.CAqDO0tx.js"></script><script>try{{const q=new URLSearchParams(location.search).get("lang"),l=q==="en"||q==="id"?q:localStorage.getItem("portfolio-language");document.documentElement.lang=l==="id"?"id":"en";}}catch{{}}function applyTheme(){{try{{let t=localStorage.getItem('theme');document.documentElement.classList.toggle('dark',t==='dark'||(!t&&matchMedia('(prefers-color-scheme: dark)').matches));}}catch{{}}}}applyTheme();document.addEventListener('astro:after-swap',applyTheme);</script><script type="application/ld+json">{json.dumps(person,ensure_ascii=False)}</script><script type="module" src="/js/portfolio.js"></script><script type="module" src="/js/i18n.js"></script>'''
 dest=SITE/path/'index.html';dest.parent.mkdir(parents=True,exist_ok=True)
 dest.write_text(f'<!DOCTYPE html><html lang="en"><head>{head}</head><body class="antialiased">{runtime}<nav class="pf-language" aria-label="Language"><button type="button" data-language="en" aria-label="English" aria-pressed="true" lang="en">EN</button><span aria-hidden="true">/</span><button type="button" data-language="id" aria-label="Bahasa Indonesia" aria-pressed="false" lang="id">ID</button></nav>{content}{contact if page!="chat" else ""}</body></html>', encoding='utf-8')
render('home','','Moch. Syafril Ramadhani — Portfolio','Syafril’s portfolio: an Accounting student at UNU Yogyakarta with a Multimedia background and projects for web, desktop, and Android.')
render('about','about','About — Moch. Syafril Ramadhani','Profile, education, and skills of Moch. Syafril Ramadhani.')
render('projects','projects','Projects — Moch. Syafril Ramadhani','Explore Syafril’s web, desktop, and Android projects, including available apps and work in development.')
for project in projects:
 render('project','projects/'+project['slug'],project['title']+' — Moch. Syafril Ramadhani',project['description'],project_values(project))
render('chat','chat','Chat & Music — Moch. Syafril Ramadhani','Ask about Syafril and his projects, or play music using chat commands.')
api=[{**project,'short_description':project['description'],'project_url':project['url'],'is_hidden':False,'client':'Personal project','gallery':json.dumps(project['gallery']),'position':i} for i,project in enumerate(projects)]
(SITE/'api/projects.json').write_text(json.dumps(api,ensure_ascii=False,indent=2), encoding='utf-8')

# Generate SEO Sitemap & Robots.txt
sitemap_pages = [("", "1.0", "weekly"), ("about/", "0.9", "monthly"), ("projects/", "0.9", "weekly"), ("chat/", "0.8", "monthly")]
for prj in projects:
 sitemap_pages.append((f"projects/{prj['slug']}/", "0.8", "monthly"))

entries = [f'  <url>\n    <loc>https://syafril.my.id/{u}</loc>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>' for u, prio, freq in sitemap_pages]
sitemap_content = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(entries) + '\n</urlset>\n'
(SITE/'sitemap.xml').write_text(sitemap_content, encoding='utf-8')

robots_content = "User-agent: *\nAllow: /\n\nSitemap: https://syafril.my.id/sitemap.xml\nSitemap: https://syafril.pages.dev/sitemap.xml\n"
(SITE/'robots.txt').write_text(robots_content, encoding='utf-8')

print(f'Built {4+len(projects)} pages, sitemap.xml, robots.txt, with SEO tags and {len(projects)} projects.')

