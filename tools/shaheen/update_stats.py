"""Generate a truthful SVG from GitHub APIs; no third-party Python packages."""
import datetime as dt
import html
import json
import os
from pathlib import Path
import urllib.request

USER = "MohammadShaheen3"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/shaheen/activity.svg"
QUERY = """query($login:String!) {
 user(login:$login) {
  contributionsCollection {
   contributionCalendar {
    totalContributions
    weeks { contributionDays { date weekday contributionCount contributionLevel } }
   }
  }
 }
}"""
COLORS = {"NONE":"#18312b","FIRST_QUARTILE":"#155d44","SECOND_QUARTILE":"#18865a",
          "THIRD_QUARTILE":"#22ba78","FOURTH_QUARTILE":"#75f5a8"}

def fetch(path, token="", payload=None):
    data = json.dumps(payload).encode() if payload else None
    headers = {"Accept":"application/vnd.github+json","User-Agent":"shaheen-profile-stats"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if data:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request("https://api.github.com" + path, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def svg(profile=None, calendar=None, stamp=None):
    def t(x,y,label, size=16, color="#aac3bc", bold=False):
        return (f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" '
                f'fill="{color}" font-weight="{"bold" if bold else "normal"}">{html.escape(str(label))}</text>')
    a = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 320" role="img" aria-label="GitHub activity">',
         '<rect width="1000" height="320" rx="16" fill="#091612"/>',
         '<rect x="1" y="1" width="998" height="318" rx="16" fill="none" stroke="#225342"/>',
         t(28,39,"GITHUB / ACTIVITY",23,"#81f7b0",True),
         t(28,65,"Live API snapshot" if profile else "Awaiting first successful refresh",14)]
    for x,label,val in [(28,"PUBLIC REPOSITORIES",profile.get("public_repos","—") if profile else "—"),
                        (344,"FOLLOWERS",profile.get("followers","—") if profile else "—"),
                        (660,"CONTRIBUTIONS / API YEAR",calendar["totalContributions"] if calendar else "—")]:
        a += [f'<rect x="{x}" y="81" width="296" height="70" rx="8" fill="#12271f"/>',
              t(x+12,103,label,12),t(x+12,135,val,27,"#d3fce3",True)]
    if calendar:
        weeks=calendar["weeks"]
        for i,week in enumerate(weeks):
            for day in week["contributionDays"]:
                x=28+i*17
                y=165+day["weekday"]*17
                color=COLORS.get(day["contributionLevel"],COLORS["NONE"])
                label=f'{day["date"]}: {day["contributionCount"]} contributions'
                a.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="3" fill="{color}"><title>{html.escape(label)}</title></rect>')
    else:
        a += [t(28,194,"Contribution calendar unavailable until an authorized API refresh succeeds.",16),
              t(28,222,"No estimated or fabricated contribution counts are displayed.",14)]
    a += [t(28,306,("Updated UTC: "+stamp if stamp else "Not yet refreshed") + "  |  GitHub API data",12)]
    return "\n".join(a+["</svg>"])+"\n"

def main():
    token=os.environ.get("GH_TOKEN","")
    # Public REST counts; unauthenticated retry if repository token is restricted.
    try:
        profile=fetch("/users/"+USER,token)
    except Exception:
        profile=fetch("/users/"+USER)
    calendar=None
    try:
        result=fetch("/graphql",token,{"query":QUERY,"variables":{"login":USER}})
        calendar=result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        if not isinstance(calendar["weeks"],list) or not isinstance(calendar["totalContributions"],int):
            raise ValueError("invalid contribution calendar")
    except Exception:
        print("::warning::Contribution calendar unavailable with this token; publishing public repository and follower counts only.")
    OUT.write_text(svg(profile,calendar,dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")),encoding="utf-8")

if __name__=="__main__":
    main()
