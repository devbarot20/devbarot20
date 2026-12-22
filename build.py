"""Builds the profile cards. Run by GitHub Actions; edit the text below to update."""
import os, json, datetime, urllib.request
from html import escape
USER="devbarot20"
BG,LINE,FG,MUTED,CHIP="#151b23","#2a323d","#f0f6fc","#9198a1","#1e252f"
SHADES=["#202833","#0f4c4a","#14746f","#1fa59a","#5eead4"]

def T(x,y,s,size=16,fill=FG,weight=400,anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'
def R(x,y,w,h,fill,rx=3,extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'
def card(name,w,h,body):
    open(f"assets/{name}.svg","w").write(
      f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
      f'<rect x="4" y="4" width="{w-8}" height="{h-8}" rx="16" fill="{BG}" stroke="{LINE}"/>{body}</svg>')

def static():
    b=T(34,58,"Dev Barot",19,weight=600)+T(34,82,"Full stack developer in Navsari, Gujarat",15,MUTED)
    b+=T(34,138,"I build web apps from",34,weight=700)+T(34,178,"screen to database.",34,weight=700)
    b+=T(34,222,"React, Node.js, MongoDB and PostgreSQL.",15,MUTED)+T(34,246,"Open to work.",15,SHADES[4],600)
    # "DB" drawn in tiles
    art=["1110.1110","1..1.1..1","1..1.1..1","1..1.1110","1..1.1..1","1..1.1..1","1110.1110"]
    b+='<style>.p{animation:a .5s both}@keyframes a{from{opacity:0}}@media(prefers-reduced-motion:reduce){.p{animation:none}}</style>'
    for r,row in enumerate(art):
        for c,v in enumerate(row):
            on=v=="1"
            b+=R(540+c*31,45+r*31,26,26,SHADES[2+(r+c)%3] if on else SHADES[0],5,f'class="p" style="animation-delay:{(r+c)*.08:.2f}s"' if on else "")
    card("hero",850,300,b)
    b=""
    for i,(k,v) in enumerate([("Studying","B.Tech Computer Engineering, MBIT"),("Previously","Web developer intern, Prelytix"),("Building","Full stack apps and Mise for Android"),("Off-screen","Video editing, photography, movies")]):
        b+=T(32,52+i*42,k,15,MUTED)+T(140,52+i*42,v,15)
    card("about",560,210,b)
    def link(name,w,h,label,main,sub=""):
        b=T(24,40,label,14,MUTED)+T(w-24,40,"↗",18,MUTED,anchor="end")
        b+=T(24,h-48 if sub else h-28,main,22 if sub else 17,weight=600)+(T(24,h-24,sub,13,MUTED) if sub else "")
        card(name,w,h,b)
    link("portfolio",290,210,"Portfolio","Dev Barot","Projects and contact")
    link("linkedin",283,110,"LinkedIn","in/devbarot20")
    link("instagram",283,110,"Instagram","@dev._.barot20")
    link("email",283,110,"Email","Write to me")
    link("mise",283,150,"Meal planner and cookbook","Mise","React, JWT, Cloudinary")
    link("documind",283,150,"PDF question answering","DocuMind AI","RAG, pgvector")
    link("herbhex",283,150,"Herbal skincare store","HerbHex","React, Context API")
    rows=[("Languages",["JavaScript","Python","SQL","HTML","CSS"]),("Frontend",["React","Tailwind CSS"]),("Backend",["Node.js","Express","REST APIs","JWT"]),("Data",["MongoDB","PostgreSQL","pgvector"]),("Tools",["Git","Vercel","Premiere Pro"])]
    b=""
    for i,(k,items) in enumerate(rows):
        y=28+i*44; b+=T(32,y+21,k,15,MUTED); x=160
        for s in items:
            w=int(len(s)*8.2)+28
            b+=R(x,y,w,32,CHIP,8,f'stroke="{LINE}"')+T(x+w/2,y+21,s,14,anchor="middle"); x+=w+10
    card("stack",850,260,b)

def gql(q):
    req=urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":q}).encode(),{"Authorization":"bearer "+os.environ["GITHUB_TOKEN"]})
    d=json.load(urllib.request.urlopen(req))
    if "errors" in d: raise SystemExit(d["errors"])
    return d["data"]["user"]

def stats():
    days=[];total=prs=stars=0;langs={};streak=longest=0;year_total=0;level={}
    live="GITHUB_TOKEN" in os.environ
    if live:
        u=gql(f'{{user(login:"{USER}"){{pullRequests{{totalCount}} contributionsCollection{{contributionYears}} repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){{nodes{{stargazerCount languages(first:10){{edges{{size node{{name}}}}}}}}}}}}}}}}')
        prs=u["pullRequests"]["totalCount"]
        for n in u["repositories"]["nodes"]:
            stars+=n["stargazerCount"]
            for e in n["languages"]["edges"]: langs[e["node"]["name"]]=langs.get(e["node"]["name"],0)+e["size"]
        today=datetime.date.today().isoformat(); counts={}
        for yr in sorted(u["contributionsCollection"]["contributionYears"]):
            c=gql(f'{{user(login:"{USER}"){{contributionsCollection(from:"{yr}-01-01T00:00:00Z",to:"{yr}-12-31T23:59:59Z"){{contributionCalendar{{totalContributions weeks{{contributionDays{{date contributionCount}}}}}}}}}}}}')["contributionsCollection"]["contributionCalendar"]
            total+=c["totalContributions"]
            if str(yr)==today[:4]: year_total=c["totalContributions"]
            for w in c["weeks"]:
                for d in w["contributionDays"]:
                    if d["date"]<=today: counts[d["date"]]=d["contributionCount"]
        start=datetime.date.fromisoformat(min(counts)) if counts else datetime.date.today()
        d=start
        while d.isoformat()<=today:
            days.append(counts.get(d.isoformat(),0)); d+=datetime.timedelta(1)
        run=0
        for n in days: run=run+1 if n else 0; longest=max(longest,run)
        for n in (days if days[-1] else days[:-1])[::-1]:
            if not n: break
            streak+=1
    v=lambda n: f"{n:,}" if live else "–"
    shade=lambda n: SHADES[0 if not n else min(4,1+n//3)]
    year=datetime.date.today().year
    recent=([0]*371+days)[-371:]
    b=T(24,40,"Current streak",14,MUTED)+T(24,105,v(streak),48,weight=700)+T(24,132,"days",14,MUTED)
    for i,n in enumerate(recent[-14:]): b+=R(24+i*17,148,12,12,shade(n))
    b+=T(24,190,"Longest",13,MUTED)+T(259,190,v(longest),13,anchor="end")
    card("streak",283,210,b)
    b=T(24,40,f"Contributions in {year}",14,MUTED)+T(24,105,v(year_total),48,weight=700)
    for i,(k,n) in enumerate([("All time",total),("Pull requests",prs),("Stars earned",stars)]):
        b+=T(24,142+i*24,k,13,MUTED)+T(259,142+i*24,v(n),13,anchor="end")
    card("totals",283,210,b)
    top=sorted(langs.items(),key=lambda x:-x[1])[:4]; s=sum(langs.values()) or 1
    b=T(24,40,"Top languages",14,MUTED); x=24
    b+=R(24,56,235,8,SHADES[0])
    for i,(k,n) in enumerate(top):
        w=235*n/s; col=SHADES[4-i]; b+=R(round(x,1),56,round(w,1),8,col,0); x+=w
        b+=R(24,88+i*28,10,10,col)+T(42,98+i*28,k,14)+T(259,98+i*28,f"{100*n/s:.0f}%",13,MUTED,anchor="end")
    card("languages",283,210,b)
    b=T(32,42,"Last 12 months",15,MUTED)
    first=datetime.date.today()-datetime.timedelta(370); off=(first.weekday()+1)%7
    for i,n in enumerate(recent):
        w,d=divmod(i+off,7); b+=R(32+w*14.6,64+d*14.6,11,11,shade(n),2)
    card("year",850,190,b)

static(); stats()
