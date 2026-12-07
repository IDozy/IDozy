import json, os, urllib.request, datetime, html, pathlib

query = """query($login:String!,$from:DateTime!,$to:DateTime!){
 user(login:$login){contributionsCollection(from:$from,to:$to){
 contributionCalendar{weeks{contributionDays{date contributionCount}}}
 }}}
"""
now=datetime.datetime.now(datetime.timezone.utc)
payload=json.dumps({"query":query,"variables":{"login":"IDozy","from":(now-datetime.timedelta(days=364)).isoformat(),"to":now.isoformat()}}).encode()
req=urllib.request.Request("https://api.github.com/graphql",data=payload,headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"IDozy-profile"})
with urllib.request.urlopen(req,timeout=30) as response:
    data=json.load(response)
if data.get("errors"):
    raise RuntimeError("GitHub GraphQL returned errors")
weeks=data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 420" role="img" aria-label="GitHub contribution calendar in 3D">','<rect width="1000" height="420" rx="15" fill="#0d1117"/>','<text x="28" y="35" fill="#c4b5fd" font-family="sans-serif" font-size="19">Contribution orbit · Last 365 days</text>']
total=0
for i,week in enumerate(weeks):
    for day in sorted(week["contributionDays"],key=lambda d:d["date"],reverse=True):
        r=(datetime.date.fromisoformat(day["date"]).weekday()+1)%7
        n=day["contributionCount"]
        total+=n
        x=35+i*16+r*10
        y=160+i*3-r*8
        h=min(100,round(n**0.65*8)) if n else 0
        top="#222b3d" if not n else "#7665d5" if n<5 else "#59bcd4" if n<15 else "#b2a1ff"
        parts.append(f'<g><title>{html.escape(day["date"])}: {n} contributions</title><path d="M{x} {y-h} l16 3 v{h} l-16 -3 z" fill="#413576"/><path d="M{x+16} {y-h+3} l10 -8 v{h} l-10 8 z" fill="#514b98"/><path d="M{x} {y-h} l16 3 10 -8 -16 -3 z" fill="{top}" stroke="#303b50" stroke-width=".6"/></g>')
parts.append(f'<text x="28" y="390" fill="#9daec9" font-family="sans-serif" font-size="14">{total} contributions visible to the API · Updated {now.date().isoformat()} UTC</text></svg>')
out=pathlib.Path("assets/generated/contributions.svg")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("".join(parts),encoding="utf-8")
