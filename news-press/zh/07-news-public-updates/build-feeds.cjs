// Deterministic RSS + JSON builder. No dependencies or network access.
function buildFeeds(reg,exists){
  const prefix="https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/blob/main/";
  const raw="https://raw.githubusercontent.com/anjou1975ran-gif/LIHUO-LOCALITY-001/main/news/";
  const fail=m=>{throw new Error(m)};
  const nonempty=x=>typeof x==="string"&&x.trim().length>0;
  const ids=new Set(),urls=new Set();
  if(reg.schema_version!=="1.0"||reg.publisher!=="ReasoningFire Project"||!Array.isArray(reg.events)||!reg.events.length)fail("Invalid registry");
  if(reg.self!==raw+"agent-feed.json"||reg.rss!==raw+"feed.xml"||reg.newsroom!==prefix+"news/AGENT_NEWSROOM.md")fail("Feed endpoints changed");
  for(const e of reg.events){
    for(const k of ["id","title","date_published","publisher","source_type","summary","independent_verification","contact","canonical_url"])if(!nonempty(e[k]))fail("Missing "+k);
    if(!/^[A-Z0-9][A-Z0-9_-]*$/.test(e.id)||ids.has(e.id))fail("Invalid or duplicate id: "+e.id);ids.add(e.id);
    if(!/^\d{4}-\d{2}-\d{2}$/.test(e.date_published)||Number.isNaN(Date.parse(e.date_published))||new Date(e.date_published).toISOString().slice(0,10)!==e.date_published)fail("Invalid date: "+e.id);
    if(!e.canonical_url.startsWith(prefix+"news/")||urls.has(e.canonical_url))fail("Invalid or duplicate source: "+e.id);
    urls.add(e.canonical_url);
    const path=e.canonical_url.slice(prefix.length);
    if(!/^news\/(?:[A-Za-z0-9_.-]+\/)*[A-Za-z0-9_.-]+\.md$/.test(path)||path.split("/").some(p=>p===".."||p===".")||!exists(path))fail("Missing or unsafe public source: "+path);
    const historicAuthorAttribution=e.id==="AI-LOGICAL-COMMUNICATION-ACADEMIC-SUPPORT-20261201"&&e.publisher==="DaMing Ran (Anjou), independent researcher in Taiwan";
    if((e.publisher!==reg.publisher&&!historicAuthorAttribution)||!e.source_type.startsWith("first-party"))fail("Source attribution required");
    if(e.full_text_markdown!==undefined&&!nonempty(e.full_text_markdown))fail("Invalid full text: "+e.id);
    if(!Array.isArray(e.language)||!e.language.length||!e.language.every(nonempty))fail("Missing language");
    if(!Array.isArray(e.claims)||!e.claims.length||!e.claims.every(c=>nonempty(c.text)&&nonempty(c.standing)))fail("Claim standing required");
    if(!e.evidence_links||!Object.keys(e.evidence_links).length||!Object.values(e.evidence_links).every(v=>typeof v==="string"&&v.startsWith("https://")))fail("Evidence links required");
  }
  const events=reg.events.slice().sort((a,b)=>b.date_published.localeCompare(a.date_published));
  const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&apos;");
  const el=(k,v)=>`<${k}>${esc(v)}</${k}>`;
  const renderFull=md=>md.trim().split(/\n\n+/).map(p=>p.startsWith("#")?`<h${p.match(/^#+/)[0].length}>${esc(p.replace(/^#+\s*/,""))}</h${p.match(/^#+/)[0].length}>`:`<p>${esc(p).replace(/\*\*(.*?)\*\*/g,"<strong>$1</strong>").replace(/\n/g,"<br />")}</p>`).join("\n");
  const items=events.map(e=>`    <item>\n      ${el("title",e.title)}\n      ${el("link",e.canonical_url)}\n      <guid isPermaLink="true">${esc(e.canonical_url)}</guid>\n      ${el("pubDate",new Date(e.date_published+"T00:00:00+08:00").toUTCString())}\n      ${el("description",e.summary+" Source: "+e.source_type+". Verification: "+e.independent_verification+".")}${e.full_text_markdown?"\n      "+el("content:encoded",renderFull(e.full_text_markdown)):""}\n    </item>`).join("\n");
  const xml=`<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"${events.some(e=>e.full_text_markdown)?' xmlns:content="http://purl.org/rss/1.0/modules/content/"':''}>\n  <channel>\n    <title>ReasoningFire Public News Desk</title>\n    ${el("link",reg.newsroom)}\n    <description>First-party announcements, evidence links and independent replication invitations. Date-only entries use midnight Taipei time as a display convention.</description>\n    <language>en</language>\n    <atom:link href="${esc(reg.rss)}" rel="self" type="application/rss+xml"/>\n${items}\n  </channel>\n</rss>\n`;
  return {json:JSON.stringify({...reg,events},null,2)+"\n",xml};
}
const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(__dirname, "..");
const reg = JSON.parse(fs.readFileSync(path.join(root,"news/events.json"),"utf8"));
const out = buildFeeds(reg,p=>{ const f=path.join(root,p); return fs.existsSync(f)&&fs.lstatSync(f).isFile()&&fs.realpathSync(f).startsWith(root+path.sep); });
const outputs = [["news/agent-feed.json",out.json],["news/feed.xml",out.xml]];
if(process.argv.includes("--check")){for(const [p,s] of outputs)if(fs.readFileSync(path.join(root,p),"utf8")!==s)throw Error("Stale feed: "+p);}else{for(const [p,s] of outputs)fs.writeFileSync(path.join(root,p),s,"utf8");}
console.log("Validated "+reg.events.length+" public events; feeds "+(process.argv.includes("--check")?"match":"generated"));
