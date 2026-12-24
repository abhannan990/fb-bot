"""Read-only: Shorts length vs views inside similar channels (last 180 days)."""
import json, os, re, urllib.parse, urllib.request, concurrent.futures as cf
E=os.environ
def call(u,d=None,h={}): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode(d).encode() if d else None,headers=h),timeout=60))
tok=call("https://oauth2.googleapis.com/token",{"client_id":E["CID"],"client_secret":E["CS"],"refresh_token":E["RT"],"grant_type":"refresh_token"})["access_token"]
yt=lambda p,**k: call("https://www.googleapis.com/youtube/v3/"+p+"?"+urllib.parse.urlencode(k),None,{"Authorization":"Bearer "+tok})
seeds=json.load(open("check/seeds.json"))
ch={v["snippet"]["channelId"]:v["snippet"]["channelTitle"] for v in yt("videos",part="snippet",id=",".join(seeds))["items"]}
def one(c):
    try:
        ids,pg=[],None
        for _ in range(4):
            j=yt("playlistItems",part="contentDetails",playlistId="UU"+c[2:],maxResults=50,**({"pageToken":pg} if pg else {}))
            ids+=[x["contentDetails"]["videoId"] for x in j["items"]]; pg=j.get("nextPageToken")
            if not pg: break
        r=[]
        for i in range(0,len(ids),50):
            for v in yt("videos",part="snippet,statistics,contentDetails",id=",".join(ids[i:i+50]))["items"]:
                m=[int(x or 0) for x in re.match(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",v["contentDetails"]["duration"]).groups()]
                r.append([v["id"],v["snippet"]["title"],v["snippet"]["publishedAt"],m[0]*3600+m[1]*60+m[2],int(v["statistics"].get("viewCount",0)),int(v["statistics"].get("likeCount",0)),int(v["statistics"].get("commentCount",0))])
        return ch[c],r
    except Exception as e: return ch[c],str(e)
os.makedirs("out",exist_ok=True)
with cf.ThreadPoolExecutor(6) as x: json.dump(dict(x.map(one,ch)),open("out/scan.json","w"))
