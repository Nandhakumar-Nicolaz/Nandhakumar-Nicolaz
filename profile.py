import datetime, re, urllib.request, pathlib, json
user='Nandhakumar-Nicolaz'
def get(url):
    return urllib.request.urlopen(url,timeout=25).read().decode()
html=get('https://github.com/users/'+user+'/contributions')
repos=json.loads(get('https://api.github.com/users/'+user))['public_repos']
counts=dict(re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>(No|[\d,]+) contributions? on',html))
cells=re.findall(r'data-date="([\d-]+)"[^>]*id="(contribution-day-component-(\d+)-(\d+))"[^>]*data-level="(\d)"',html)
assert len(cells)>350 and all(c[1] in counts for c in cells)
today=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
total=active=best=run=0
grid=''
points=[]
for date,key,row,col,level in sorted(cells):
    if date>today: continue
    n=int(counts[key].replace('No','0').replace(',',''))
    total+=n
    if n:
        active+=1
        run+=1
        best=max(best,run)
    elif date<today: run=0
    x,y=34+16*int(col),273+16*int(row)
    color=['#39284a','#7448a2','#9957ce','#be83ee','#ebc9ff'][int(level)]
    grid+=f'<rect x="{x}" y="{y}" width="13" height="13" rx="3" fill="{color}"/>'
    points.append((int(row),x if int(row)%2==0 else -x,x+6.5,y+6.5))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="912" height="408" viewBox="0 0 912 408"><rect width="912" height="408" rx="20" fill="#21162e"/><g text-anchor="middle" font-family="Verdana,sans-serif">'
def label(x,y,size,color,s):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{s}</text>'
for i,(title,v) in enumerate([('Contributions',total),('Active days',active),('Current streak',run),('Best streak',best)]):
    x=114+228*i
    svg+=label(x,57,36,'#edd5ff',v)+label(x,88,18,'#d8b4fe',title)
svg+='<path stroke="#543762" d="M32 112H880M32 244H880"/>'
for i,(title,v) in enumerate([('Public repos',repos),('Active days',active),('Day streak',best)]):
    x=152+i*304
    tier=max([k for k in [1,3,5,7,10,14,21,30,50,75,100,150,200,300,365] if k<=v],default=0)
    svg+=f'<g transform="translate({x} 137)" fill="#cf94ff"><path d="M-16 0H16Q16 24 3 28V36H12V41H-12V36H-3V28Q-16 24 -16 0"/><path fill="none" stroke="#cf94ff" stroke-width="4" d="M-14 5H-24Q-24 20 -9 21M14 5H24Q24 20 9 21"/><path fill="#482665" d="M0 4L3 10L9 11L4 15L5 21L0 18L-5 21L-4 15L-9 11L-3 10Z"/></g>'
    svg+=label(x,214,19,'#eedaff',title+' · '+(str(tier)+'+' if tier else 'Locked'))
path='M'+' '.join(f'{x},{y}' for _,__,x,y in sorted(points))
svg+='</g>'+grid+f'<defs><path id="route" d="{path}"/></defs>'
for i in range(8,-1,-1):
    color=['#fff2ff','#f3d7ff','#eabaff','#dda1ff','#d182ff','#c062ff','#ae42ff','#9d31f4','#851ae2'][i]
    svg+=f'<g><circle r="7" fill="{color}"/>'
    if not i: svg+='<circle cx="3" cy="-3" r="1.6"/><circle cx="3" cy="3" r="1.6"/>'
    svg+=f'<animateMotion dur="36s" begin="-{36-i*.09}s" repeatCount="indefinite" rotate="auto"><mpath href="#route"/></animateMotion></g>'
pathlib.Path('art/activity.svg').write_text(svg+'</svg>',encoding='utf8')
