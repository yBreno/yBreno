import datetime as dt
import json
import subprocess
from pathlib import Path

def fetch(args=''):
    query = '''{user(login:"yBreno"){createdAt repositories(privacy:PUBLIC,ownerAffiliations:[OWNER]){totalCount}
    contributionsCollection%s{totalCommitContributions contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionLevel}}}}}}''' % args
    return json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))['data']['user']

user = fetch()
calendar = user['contributionsCollection']['contributionCalendar']
start = int(user['createdAt'][:4])
today = dt.datetime.now(dt.timezone.utc)
total = commits = 0
for year in range(start,today.year+1):
    end = min(today,dt.datetime(year,12,31,23,59,59,tzinfo=dt.timezone.utc))
    data = fetch(f'(from:"{year}-01-01T00:00:00Z",to:"{end:%Y-%m-%dT%H:%M:%SZ}")')['contributionsCollection']
    total += data['contributionCalendar']['totalContributions']
    commits += data['totalCommitContributions']

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="414" viewBox="0 0 960 414" font-family="DejaVu Sans Mono,monospace">']
def box(x,y,w,h,color='#12121d',r=12):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
def label(x,y,value,color='#aaa6be',size=13):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{value}</text>')

for i,(value,title,note,color) in enumerate([
    (total,'CONTRIBUIÇÕES',f'desde {start}','#b994ff'),
    (commits,'COMMITS',f'desde {start}','#48dfff'),
    (calendar['totalContributions'],'NO ÚLTIMO ANO','contribuições','#5deaab'),
    (user['repositories']['totalCount'],'REPOSITÓRIOS','públicos','#ff87bd')]):
    x = 244*i
    box(x,0,228,175)
    box(x+22,23,30,4,color,2)
    label(x+20,94,value,'#faf6ff',44)
    label(x+22,128,title,color,15)
    label(x+22,151,note)
box(0,190,960,224)
label(25,222,'CONTRIBUIÇÕES NO ÚLTIMO ANO','#bf9aff',15)
colors = ['#20202e','#39265b','#60399b','#925aff','#c6a9ff']
for j,name in enumerate(['seg','qua','sex']):
    label(24,286+j*32,name)
last = -60
for i,week in enumerate(calendar['weeks']):
    for day in week['contributionDays']:
        date = dt.date.fromisoformat(day['date'])
        x = 66+i*16
        if date.day == 1 and x-last >= 46 and x < 925:
            label(x,252,'jan fev mar abr mai jun jul ago set out nov dez'.split()[date.month-1])
            last = x
        level = 'NONE FIRST_QUARTILE SECOND_QUARTILE THIRD_QUARTILE FOURTH_QUARTILE'.split().index(day['contributionLevel'])
        box(x,259+16*day['weekday'],13,13,colors[level],3)
label(25,394,'Dados disponíveis pela API do GitHub')
label(756,394,'menos')
for i,c in enumerate(colors):
    box(808+i*16,383,13,13,c,3)
label(897,394,'mais')
Path('profile/activity.svg').write_text(''.join(svg)+'</svg>',encoding='utf-8')
