# SEO extension, exec'd at end of gen.py (shares its globals: srv,S,head,FOOT,badge,slug,PL,CATS,cnt,llm)
import math, html as H
PP={"<=30d":25,"30-90d":15,"90-365d":5,">365d":0}
CN=dict(CATS)
# install snippets verified from the package README on npm/PyPI (2026-10-15); others omitted
INST={
"ChromeDevTools/chrome-devtools-mcp":('{"mcpServers":{"chrome-devtools":{"command":"npx","args":["-y","chrome-devtools-mcp@latest"]}}}',"npm README"),
"microsoft/playwright-mcp":('{"mcpServers":{"playwright":{"command":"npx","args":["@playwright/mcp@latest"]}}}',"npm README"),
"firecrawl/firecrawl-mcp-server":('{"mcpServers":{"firecrawl":{"command":"npx","args":["-y","firecrawl-mcp"],"env":{"FIRECRAWL_API_KEY":"YOUR_KEY"}}}}',"npm README"),
"exa-labs/exa-mcp-server":('{"mcpServers":{"exa":{"url":"https://mcp.exa.ai/mcp"}}}',"npm README (hosted remote endpoint)"),
"makenotion/notion-mcp-server":('{"mcpServers":{"notion":{"command":"npx","args":["-y","@notionhq/notion-mcp-server"]}}}',"npm README — note: no longer actively maintained"),
"haris-musa/excel-mcp-server":('uvx excel-mcp-server stdio',"PyPI README"),
}
def parts(s):
    st=round(10*math.log10(s["stars"])/5) if s["stars"]>0 else 0
    p=[("Repository exists",25,25),("Not archived",0 if s["archived"] else 20,20),("Last push recency ("+PL[s["push"]].replace("&gt;",">")+")",PP[s["push"]],25),("Package verified on npm/PyPI","20 ("+s["package"].split(":",1)[1]+")" if s["package"] else "0 (unchecked)",20),(f"Stars ({s['stars']:,})",st,10)]
    tot=0 if not s.get('exists',True) else 25+(0 if s["archived"] else 20)+PP[s["push"]]+(20 if s["package"] else 0)+st
    return p,tot
def summ(s):
    return f'{s["repo"]} MCP server: health {s["score"]}/100 ({s["label"]}), {s["stars"]:,} GitHub stars, last push {PL[s["push"]].replace("&gt;",">")}, '+("archived on GitHub" if s["archived"] else "not archived")+f'. Checked {CD}.'
os.makedirs("server",exist_ok=True); os.makedirs("compare",exist_ok=True)
pages=[]  # (path,title,summary)
for s in srv:
    sl=slug(s["repo"]); path=f"/server/{sl}.html"; name=s["repo"].split("/")[1]
    p,tot=parts(s); assert tot==s["score"],(s["repo"],tot,s["score"])
    alts=[a for a in srv if a["category"]==s["category"] and a is not s][:5]
    t=f'{name} MCP server: status, health score &amp; install'
    d=H.escape(summ(s))
    ld=[{"@context":"https://schema.org","@type":"SoftwareApplication","name":s["repo"],"applicationCategory":"DeveloperApplication","operatingSystem":"Cross-platform","url":S+path,"sameAs":"https://github.com/"+s["repo"],"description":summ(s),"dateModified":CD,"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}},
        {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"MCP Status","item":S+"/"},{"@type":"ListItem","position":2,"name":CN[s["category"]].replace("&amp;","&"),"item":f'{S}/category/{s["category"]}.html'},{"@type":"ListItem","position":3,"name":s["repo"],"item":S+path}]}]
    h=head(t,d,path,"".join('<script type="application/ld+json">'+json.dumps(x)+'</script>' for x in ld))
    h+=f'<p class="mut"><a href="/">MCP Status</a> › <a href="/category/{s["category"]}.html">{CN[s["category"]]}</a> › {s["repo"]}</p>'
    h+=f'<h1>{name} MCP server</h1><p class="lead">{H.escape(summ(s))} Source: <a href="https://github.com/{s["repo"]}">github.com/{s["repo"]}</a></p>\n'
    if "note" in s: h+=f'<div class="card"><b>⚠ Maintenance warning:</b> {s["note"]}</div>\n'
    if s["archived"]: h+='<div class="card"><b>⚠ Archived:</b> GitHub marks this repository archived (read-only). Consider an alternative below.</div>\n'
    h+=f'<h2>Latest check</h2><table><tbody><tr><td>Checked at</td><td>{CHECKED}</td></tr><tr><td>Health</td><td>{badge(s)}</td></tr><tr><td>Rank</td><td>#{s["rank"]} of {len(srv)}</td></tr><tr><td>Category</td><td><a href="/category/{s["category"]}.html">{CN[s["category"]]}</a></td></tr><tr><td>Stars</td><td>{s["stars"]:,}</td></tr><tr><td>Archived</td><td>{"yes" if s["archived"] else "no"}</td></tr><tr><td>Last push</td><td>{PL[s["push"]]}</td></tr><tr><td>Package</td><td>{H.escape(s["package"]) if s["package"] else "unchecked"}</td></tr></tbody></table>\n'
    h+='<h2>Score breakdown</h2><table><thead><tr><th>Signal</th><th>Points</th><th>Max</th></tr></thead><tbody>'+"".join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a,b,c in p)+f'<tr><td><b>Total</b></td><td><b>{tot}</b></td><td>100</td></tr></tbody></table>\n'
    h+='<h2>Install</h2>'
    if s["repo"] in INST:
        cfg,src=INST[s["repo"]]
        h+=f'<p class="mut">Verified from the {src} on 2026-10-15.</p><pre><code>{H.escape(cfg)}</code></pre>\n'
    else: h+=f'<p class="mut">No install snippet yet — we only publish commands verified against the package registry. See the <a href="https://github.com/{s["repo"]}#readme">project README</a>.</p>\n'
    if alts: h+=f'<h2>Alternatives in {CN[s["category"]]}</h2><ul>'+"".join(f'<li><a href="/server/{slug(a["repo"])}.html">{a["repo"]}</a> — {badge(a)}</li>' for a in alts)+'</ul>\n'
    open(f"server/{sl}.html","w").write(h+FOOT); pages.append((path,f'{s["repo"]} MCP server',summ(s)))
COMP=[("playwright-mcp-vs-chrome-devtools-mcp-vs-browser-tools-mcp",["microsoft/playwright-mcp","ChromeDevTools/chrome-devtools-mcp","AgentDeskAI/browser-tools-mcp"]),
("playwright-mcp-vs-executeautomation-mcp-playwright",["microsoft/playwright-mcp","executeautomation/mcp-playwright"]),
("firecrawl-mcp-vs-apify-mcp",["firecrawl/firecrawl-mcp-server","apify/apify-mcp-server"]),
("browsermcp-vs-mcp-chrome",["BrowserMCP/mcp","hangwin/mcp-chrome"]),
("kubernetes-mcp-server-comparison",["containers/kubernetes-mcp-server","Flux159/mcp-server-kubernetes"]),
("n8n-mcp-vs-n8n-mcp-server",["czlonkowski/n8n-mcp","leonardsellem/n8n-mcp-server"]),
("database-mcp-toolbox-vs-postgres-mcp-vs-mysql",["googleapis/mcp-toolbox","crystaldba/postgres-mcp","benborla/mcp-server-mysql"]),
("figma-context-mcp-vs-cursor-talk-to-figma",["GLips/Figma-Context-MCP","grab/cursor-talk-to-figma-mcp"]),
("tavily-mcp-vs-brave-search-mcp-vs-exa-mcp",["tavily-ai/tavily-mcp","brave/brave-search-mcp-server","exa-labs/exa-mcp-server"]),
("ghidramcp-vs-ghidra-mcp",["LaurieWired/GhidraMCP","bethington/ghidra-mcp"]),
("mysql-mcp-server-comparison",["benborla/mcp-server-mysql","designcomputer/mysql_mcp_server"]),
("excel-mcp-server-vs-mcp-server-excel",["haris-musa/excel-mcp-server","sbroenne/mcp-server-excel"]),
("ida-pro-mcp-vs-ida-mcp",["mrexodia/ida-pro-mcp","HexRaysSA/ida-mcp"]),
("unreal-mcp-comparison",["chongdashu/unreal-mcp","ChiR24/Unreal_mcp"]),
("drawio-mcp-vs-drawio-mcp-server",["jgraph/drawio-mcp","lgazo/drawio-mcp-server"]),
("searxng-mcp-vs-duckduckgo-mcp",["ihor-sokoliuk/mcp-searxng","nickclyde/duckduckgo-mcp-server"]),
("obsidian-mcp-server-vs-mcp-obsidian",["cyanheads/obsidian-mcp-server","MarkusPfundstein/mcp-obsidian"]),
("mcp-atlassian-vs-atlassian-mcp-server",["sooperset/mcp-atlassian","atlassian/atlassian-mcp-server"]),
("ghidra-mcp-servers-comparison",["LaurieWired/GhidraMCP","bethington/ghidra-mcp","cyberkaida/reverse-engineering-assistant"]),
("cloudflare-mcp-vs-mcp-server-cloudflare",["cloudflare/mcp","cloudflare/mcp-server-cloudflare"]),
("mobile-mcp-vs-android-mcp",["mobile-next/mobile-mcp","CursorTouch/Android-MCP"]),
("claude-context-vs-serena-vs-jcodemunch-mcp",["zilliztech/claude-context","oraios/serena","jgravelle/jcodemunch-mcp"]),
("pinecone-mcp-vs-chroma-mcp-vs-qdrant-mcp",["pinecone-io/pinecone-mcp","chroma-core/chroma-mcp","qdrant/mcp-server-qdrant"]),
("basic-memory-vs-mcp-memory-service-vs-engram",["basicmachines-co/basic-memory","doobidoo/mcp-memory-service","Gentleman-Programming/engram"]),
("agentql-mcp-vs-firecrawl-mcp-vs-apify-mcp",["tinyfish-io/agentql-mcp","firecrawl/firecrawl-mcp-server","apify/apify-mcp-server"]),
("godot-mcp-servers-comparison",["hi-godot/godot-ai","Coding-Solo/godot-mcp","tugcantopaloglu/godot-mcp"]),
("youtube-transcript-mcp-comparison",["jkawamoto/mcp-youtube-transcript","kimtaeyoon83/mcp-server-youtube-transcript"]),
("azure-devops-mcp-vs-mcp-server-azure-devops",["microsoft/azure-devops-mcp","Tiberriver256/mcp-server-azure-devops"]),
("mcp-gateway-comparison",["IBM/mcp-context-forge","microsoft/mcp-gateway"]),
("mcp-proxy-and-remote-bridges-comparison",["open-webui/mcpo","sparfenyuk/mcp-proxy","punkpeye/mcp-remote"]),
("blender-mcp-comparison",["ahujasid/mcp-for-blender","EL4CTEO/rust-blender-mcp"]),
("unity-mcp-servers-comparison",["CoplayDev/unity-mcp","IvanMurzak/Unity-MCP","CoderGamester/mcp-unity"]),
("zotero-mcp-comparison",["54yyyu/zotero-mcp","cookjohn/zotero-mcp"]),
("notion-mcp-comparison",["makenotion/notion-mcp-server","suekou/mcp-notion-server"]),
("comfyui-mcp-comparison",["artokun/comfyui-mcp","Comfy-Org/comfy-mcp"]),
("excel-mcp-comparison",["haris-musa/excel-mcp-server","sbroenne/mcp-server-excel","negokaz/excel-mcp-server"]),
("figma-mcp-comparison",["GLips/Figma-Context-MCP","southleft/figma-console-mcp","grab/cursor-talk-to-figma-mcp","gethopp/figma-mcp-bridge"])]
BY={s["repo"]:s for s in srv}
for cs,rs in COMP:
    ss=[BY[r] for r in rs]; assert len({s["category"] for s in ss})==1
    nm=" vs ".join(r.split("/")[1] for r in rs); path=f"/compare/{cs}.html"; w=max(ss,key=lambda s:s["score"])
    tie=[s for s in ss if s["score"]==w["score"]]
    verdict=("Tie on health score: "+" and ".join(s["repo"] for s in tie) if len(tie)>1 else f'{w["repo"]} has the highest health score') + f' ({w["score"]}/100) as of {CD}.'
    t=f'{nm}: MCP server comparison (health, stars, maintenance)'
    cld={"@context":"https://schema.org","@type":"ItemList","name":f"{nm} MCP server comparison","description":verdict,"itemListElement":[{"@type":"ListItem","position":i+1,"name":s["repo"],"url":f"{S}/server/{slug(s['repo'])}.html"} for i,s in enumerate(sorted(ss,key=lambda x:(-x["score"],-x["stars"])))]}
    h=head(t,H.escape(f"Side-by-side {nm} comparison from dated checks. {verdict}"),path,'<script type="application/ld+json">'+json.dumps(cld)+'</script>')
    h+=f'<p class="mut"><a href="/">MCP Status</a> › <a href="/category/{ss[0]["category"]}.html">{CN[ss[0]["category"]]}</a> › Compare</p><h1>{nm}</h1><p class="lead"><b>Verdict:</b> {verdict} Data checked {CHECKED}.</p>\n'
    rows=[("Health score",lambda s:badge(s)),("Stars",lambda s:f'{s["stars"]:,}'),("Last push",lambda s:PL[s["push"]]),("Archived",lambda s:"yes" if s["archived"] else "no"),("Package",lambda s:H.escape(s["package"]) if s["package"] else "unchecked"),("Verified install snippet",lambda s:"yes" if s["repo"] in INST else "no"),("Rank (of %d)"%len(srv),lambda s:f'#{s["rank"]}')]
    h+='<table><thead><tr><th></th>'+"".join(f'<th><a href="/server/{slug(s["repo"])}.html">{s["repo"]}</a></th>' for s in ss)+'</tr></thead><tbody>'+"".join(f'<tr><td>{a}</td>'+"".join(f'<td>{f(s)}</td>' for s in ss)+'</tr>' for a,f in rows)+'</tbody></table>\n'
    for s in ss:
        if "note" in s: h+=f'<p>⚠ {s["repo"]}: {s["note"]}</p>'
    h+='<p class="mut">Comparison covers maintenance health only, not features. <a href="/methodology.html">Methodology</a>.</p>\n'
    open(f"compare/{cs}.html","w").write(h+FOOT); pages.append((path,nm+" comparison",verdict))
# compare index
ci=head("MCP server comparisons — MCP Status","Side-by-side health comparisons of popular MCP servers in the same category.","/compare/")
ci+='<h1>MCP server comparisons</h1><ul>'+"".join(f'<li><a href="{p}">{n}</a> — {v}</li>' for p,n,v in pages if p.startswith("/compare/"))+'</ul>\n'
open("compare/index.html","w").write(ci+FOOT)
# "Best MCP server for X" use-case page (tool -> tracked repos; ranking is by the same health score)
BEST=[("MySQL",["benborla/mcp-server-mysql","designcomputer/mysql_mcp_server","googleapis/mcp-toolbox","bytebase/dbhub"]),
("PostgreSQL",["crystaldba/postgres-mcp","timescale/pg-aiguide","neondatabase/mcp-server-neon","supabase/mcp","googleapis/mcp-toolbox","bytebase/dbhub"]),
("DuckDB and MotherDuck",["motherduckdb/mcp-server-motherduck"]),("ClickHouse",["ClickHouse/mcp-clickhouse"]),("Power BI",["microsoft/powerbi-modeling-mcp"]),
("Excel",["haris-musa/excel-mcp-server","sbroenne/mcp-server-excel","negokaz/excel-mcp-server"]),
("PDF and document conversion",["docling-project/docling-mcp","zcaceres/markdownify-mcp"]),
("Diagrams (draw.io, Excalidraw, charts)",["jgraph/drawio-mcp","lgazo/drawio-mcp-server","excalidraw/excalidraw-mcp","yctimlin/mcp_excalidraw","antvis/mcp-server-chart"]),
("Reverse engineering (IDA Pro, Ghidra, JADX, x64dbg)",["mrexodia/ida-pro-mcp","HexRaysSA/ida-mcp","LaurieWired/GhidraMCP","bethington/ghidra-mcp","cyberkaida/reverse-engineering-assistant","zinja-coder/jadx-ai-mcp","duty1g/x64dbg-mcp-server","svnscha/mcp-windbg","vmoranv/jshookmcp","radareorg/radare2-mcp","blacktop/ida-mcp-rs","symgraph/GhidrAssistMCP"]),
("Code search and retrieval",["jgravelle/jcodemunch-mcp","oraios/serena","CodeGraphContext/CodeGraphContext","DeusData/codebase-memory-mcp","MinishLab/semble","vitali87/code-graph-rag","zilliztech/claude-context"]),
("Code quality (SonarQube)",["SonarSource/sonarqube-mcp-server"]),("NixOS",["utensils/mcp-nixos"]),
("Unreal Engine",["chongdashu/unreal-mcp","ChiR24/Unreal_mcp"]),("Unity",["CoplayDev/unity-mcp","IvanMurzak/Unity-MCP","CoderGamester/mcp-unity"]),
("Robotics (ROS)",["robotmcp/ros-mcp-server"]),
("Private web search",["ihor-sokoliuk/mcp-searxng","nickclyde/duckduckgo-mcp-server","brave/brave-search-mcp-server","KnockOutEZ/wigolo","kagisearch/kagimcp"]),
("Reddit",["karanb192/reddit-mcp-buddy"]),
("Stock trading and market data",["alpacahq/alpaca-mcp-server","atilaahmettaner/tradingview-mcp","financial-datasets/mcp-server","wshobson/maverick-mcp"]),
("Stealth / anti-bot browsing",["vibheksoni/stealth-browser-mcp","brightdata/brightdata-mcp"]),
("Task management",["Doist/todoist-mcp","makeplane/plane-mcp-server","atlassian/atlassian-mcp-server","sooperset/mcp-atlassian","mondaycom/mcp"]),
("Messaging (Slack, WhatsApp, Telegram, LINE)",["korotovsky/slack-mcp-server","lharries/whatsapp-mcp","chigwell/telegram-mcp","line/line-bot-mcp-server"]),
("Obsidian",["cyanheads/obsidian-mcp-server","MarkusPfundstein/mcp-obsidian","bitbonsai/mcpvault","coddingtonbear/obsidian-local-rest-api"]),
("YouTube (transcripts and channel management)",["jkawamoto/mcp-youtube-transcript","kimtaeyoon83/mcp-server-youtube-transcript","eat-pray-ai/yutu"]),
("CAD (FreeCAD, KiCad, AutoCAD)",["neka-nat/freecad-mcp","mixelpixx/KiCAD-MCP-Server","puran-water/autocad-mcp"]),
("Photoshop",["alisaitteke/photoshop-mcp"]),
("Maps and geocoding",["mapbox/mcp-server"]),
("Flight search",["punitarani/fli"]),
("SEC filings and financial data",["dgunning/edgartools","akfamily/aktools","financial-datasets/mcp-server"]),
("Self-hosted infrastructure (Coolify, Proxmox, SSH, UniFi)",["StuMason/coolify-mcp","RekklesNA/ProxmoxMCP-Plus","bvisible/mcp-ssh-manager","tufantunc/ssh-mcp","sirkirby/unifi-mcp","classfang/ssh-mcp-server"]),
("Kubernetes",["Flux159/mcp-server-kubernetes","containers/kubernetes-mcp-server","skyhook-io/radar","rohitg00/kubectl-mcp-server"]),
("Mobile app automation (iOS, Android)",["mobile-next/mobile-mcp","callstack/agent-device","software-mansion/argent","joshuayoes/ios-simulator-mcp","CursorTouch/Android-MCP","jfarcand/mirroir-mcp"]),
("Smart home",["homeassistant-ai/ha-mcp","mihai-dinculescu/tapo"]),
("Jira and Confluence",["sooperset/mcp-atlassian","atlassian/atlassian-mcp-server"]),
("Figma",["GLips/Figma-Context-MCP","southleft/figma-console-mcp","grab/cursor-talk-to-figma-mcp","gethopp/figma-mcp-bridge"]),
("Telegram",["chigwell/telegram-mcp"]),
("SEO and Google Search Console",["AminForou/mcp-gsc","googleanalytics/google-analytics-mcp"]),
("Godot game engine",["hi-godot/godot-ai","Coding-Solo/godot-mcp","tugcantopaloglu/godot-mcp"]),
("macOS apps (Messages, Contacts, Reminders, screenshots)",["mattt/iMCP","supermemoryai/apple-mcp","openclaw/Peekaboo"]),
("Web scraping and crawling for LLMs",["firecrawl/firecrawl-mcp-server","apify/apify-mcp-server","0xMassi/webclaw","fastcrw/crw","coleam00/mcp-crawl4ai-rag","jina-ai/MCP"]),
("AWS and Azure",["awslabs/mcp","aws/agent-toolkit-for-aws","microsoft/mcp"]),
("NotebookLM",["PleasePrompto/notebooklm-mcp","jacob-bd/gemini-notebook-mcp-cli"]),
("Human-in-the-loop feedback",["Minidoracat/mcp-feedback-enhanced","noopstudios/interactive-feedback-mcp"]),
("Legal research (Korean law)",["chrisryugj/korean-law-mcp"]),
("Redis",["redis/mcp-redis"]),
("Cloudflare",["cloudflare/mcp","cloudflare/mcp-server-cloudflare"]),
("Google Cloud Run deployment",["GoogleCloudPlatform/cloud-run-mcp"]),
("Next.js",["vercel/next-devtools-mcp"]),
("API testing (Postman)",["postmanlabs/postman-mcp-server"]),
("GraphQL APIs",["apollographql/apollo-mcp-server"]),
("Music production (Ableton Live)",["ahujasid/ableton-mcp"]),
("Video editing (Premiere Pro, DaVinci Resolve)",["hetpatel-11/Adobe_Premiere_Pro_MCP","samuelgursky/davinci-resolve-mcp"]),
("ComfyUI image generation",["artokun/comfyui-mcp","Comfy-Org/comfy-mcp"]),
("Google Docs and Sheets",["a-bonus/google-docs-mcp","taylorwilsdon/google_workspace_mcp"]),
("Persistent memory for coding agents",["Gentleman-Programming/engram","doobidoo/mcp-memory-service","DeusData/codebase-memory-mcp","basicmachines-co/basic-memory","supermemoryai/supermemory-mcp"]),
("Library and repo documentation lookup (DeepWiki, Context7)",["upstash/context7","regenrek/deepwiki-mcp","ref-tools/ref-tools-mcp","NSHipster/sosumi.ai"]),
("Project management (Plane)",["makeplane/plane-mcp-server"]),
("Vector databases (Pinecone, Chroma, Qdrant)",["pinecone-io/pinecone-mcp","chroma-core/chroma-mcp","qdrant/mcp-server-qdrant"]),
("Graph databases (Neo4j)",["neo4j/mcp"]),
("Elasticsearch",["elastic/mcp-server-elasticsearch"]),
("Error monitoring (Sentry)",["getsentry/toolkit"]),
("Sending email (Resend)",["resend/resend-mcp"]),
("Academic paper search (arXiv, PubMed, Semantic Scholar)",["openags/paper-search-mcp","blazickjp/arxiv-mcp-server","genomoncology/biomcp"]),
("Local RAG over your own documents",["shinpr/mcp-local-rag","coleam00/mcp-crawl4ai-rag"]),
("AI image generation (Gemini Nano Banana, ComfyUI)",["zhongweili/nanobanana-mcp-server","artokun/comfyui-mcp"]),
("Structured web data extraction (AgentQL, Firecrawl, Apify)",["tinyfish-io/agentql-mcp","firecrawl/firecrawl-mcp-server","apify/apify-mcp-server"]),
("Fitness and Strava",["r-huijts/strava-mcp","Taxuspt/garmin_mcp"]),
("Tauri desktop app development",["hypothesi/mcp-server-tauri"]),
("Authentication and identity (Auth0)",["auth0/auth0-mcp-server"]),
("MCP gateway for Docker containers",["docker/mcp-gateway"]),
("China rail tickets (12306)",["Joooook/12306-mcp"]),
("Hugging Face Hub (models, datasets, Spaces)",["huggingface/hf-mcp-server"]),
("Password manager (Bitwarden)",["bitwarden/mcp-server"]),
("Business intelligence dashboards (Tableau, Power BI)",["tableau/tableau-mcp","microsoft/powerbi-modeling-mcp"]),
("Garmin Connect fitness data",["Taxuspt/garmin_mcp","r-huijts/strava-mcp"]),
("Travel search (Airbnb, flights)",["openbnb-org/mcp-server-airbnb","punitarani/fli"]),
("Spotify",["marcelmarais/spotify-mcp-server"]),
("Airtable",["domdomegg/airtable-mcp-server"]),
("monday.com",["mondaycom/mcp"]),
("Azure DevOps",["microsoft/azure-devops-mcp","Tiberriver256/mcp-server-azure-devops"]),
("OLAP analytics databases (Apache Doris, ClickHouse)",["apache/doris-mcp-server","ClickHouse/mcp-clickhouse"]),
("Multi-engine web search (Tavily, Brave, Kagi, Perplexity in one server)",["spences10/mcp-omnisearch","tavily-ai/tavily-mcp","brave/brave-search-mcp-server","kagisearch/kagimcp"]),
("Anytype",["anyproto/anytype-mcp"]),
("Image editing (GIMP, Photoshop)",["gimp-mcp/gimp-mcp","alisaitteke/photoshop-mcp"]),
("3D modeling (Blender, Rhino)",["ahujasid/mcp-for-blender","EL4CTEO/rust-blender-mcp","jingcheng-chen/rhinomcp"]),
("ERP (Odoo)",["ivnvxd/mcp-server-odoo"]),
("MCP gateways and proxies (IBM, Microsoft, Docker)",["IBM/mcp-context-forge","microsoft/mcp-gateway","docker/mcp-gateway","samanhappy/mcphub"]),
("MCP-to-OpenAPI and stdio-to-HTTP bridges",["open-webui/mcpo","sparfenyuk/mcp-proxy","punkpeye/mcp-remote"]),
("Local filesystem access",["openai/mcpfs","mark3labs/mcp-filesystem-server"]),
("Google Cloud (gcloud, Cloud Run)",["googleapis/gcloud-mcp","GoogleCloudPlatform/cloud-run-mcp"]),
("Google Ads",["googleads/google-ads-mcp"]),
("Google Calendar",["nspady/google-calendar-mcp","taylorwilsdon/google_workspace_mcp"]),
("Zotero reference management",["54yyyu/zotero-mcp","cookjohn/zotero-mcp"]),
("Anki flashcards",["ankimcp/anki-mcp-server"]),
("Apple Developer documentation",["NSHipster/sosumi.ai","kimsungwhee/apple-docs-mcp"]),
("Biomedical and clinical research (PubMed, ClinicalTrials)",["genomoncology/biomcp"]),
("WordPress and Elementor",["msrbuilds/elementor-mcp"]),
("Pixel art (Aseprite)",["diivi/aseprite-mcp"]),
("Notion",["makenotion/notion-mcp-server","suekou/mcp-notion-server"]),
("Email (IMAP/SMTP)",["Wh1isper/mcp-email-server"]),
("Google Colab",["googlecolab/colab-mcp"]),
("JetBrains IDEs",["JetBrains/mcp-jetbrains"]),
("Code indexing and search",["johnhuang316/code-index-mcp"]),
("GIS and mapping (QGIS)",["nkarasiak/qgis-mcp"]),
("Motion graphics (Adobe After Effects)",["DaxPerera/after-effects-mcp"]),
("Screen recording (Clipy)",["clipy-recorder/clipy-mcp"]),
("Fetching web pages and HTTP requests",["zcaceres/fetch-mcp"]),
("Brazilian public data and government APIs",["Mcp-Brasil/mcp-brasil"])]
bq=[];bh=""; bl=""
for tool,rs in BEST:
    ss=sorted([BY[r] for r in rs if r in BY],key=lambda s:(s["label"] in ("Archived","Broken"),-s["score"],-s["stars"]))
    if not ss: continue
    b=ss[0]; ans=f'As of the {CD} check, {b["repo"]} scores highest ({b["score"]}/100, {b["label"]}, {b["stars"]:,} stars)'+(". Also tracked: "+", ".join(f'{s["repo"]} ({s["score"]})' for s in ss[1:]) if len(ss)>1 else "")+"."
    bq.append((f"What is the best MCP server for {tool}?",ans)); aid=slug(tool.split(" (")[0].replace(" ","-"))
    bh+=f'<h2 id="{aid}">Best MCP server for {tool}</h2><p><b>Short answer:</b> {H.escape(ans)}</p><ul>'+"".join(f'<li><a href="/server/{slug(s["repo"])}.html">{s["repo"]}</a> — {badge(s)} · {s["stars"]:,}★ · last push {PL[s["push"]]}</li>' for s in ss)+'</ul>\n'
    bl+=f"- {tool}: "+", ".join(f'{s["repo"]} ({s["score"]})' for s in ss)+"\n"
bld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in bq]}
bp=head(f"Best MCP server for MySQL, Postgres, Excel, IDA Pro, trading and more ({MON})",f"Which MCP server should you use for a specific tool? {len(bq)} use cases answered from dated health checks of {len(srv)} servers.","/best-mcp-server-for.html",'<script type="application/ld+json">'+json.dumps(bld)+'</script>')
bp+=f'<h1>Best MCP server for…</h1><p class="lead">Quick answers for {len(bq)} specific tools and use cases, ranked by the same dated <a href="/methodology.html">health score</a> (checked {CT}). Health measures maintenance, not features — check each README for fit.</p><p class="mut">'+" · ".join(f'<a href="#{slug(t.split(" (")[0].replace(" ","-"))}">{t.split(" (")[0]}</a>' for t,_ in BEST)+'</p>\n'+bh
open("best-mcp-server-for.html","w").write(bp+FOOT); pages.append(("/best-mcp-server-for.html","Best MCP server for specific tools",f"{len(bq)} use cases (MySQL, Postgres, Excel, IDA Pro, trading, ROS...) answered from health scores."))
core=[("/","Ranked list of all servers",f"All {len(srv)} servers ranked by health score."),("/status.html","Status & flags","Archived, stale and maintenance warnings."),("/methodology.html","Methodology","Exact scoring formula and limits."),("/submit.html","Submit a server","Free listing via GitHub issue."),("/compare/","Comparisons index","All head-to-head comparison pages."),("/data/servers.json","Raw data JSON","Machine-readable data for every server.")]
catp=[(f"/category/{k}.html",n.replace("&amp;","&")+" MCP servers",LEAD[k][0].replace("&amp;","&")) for k,n in CATS]
allp=core+catp+pages
llm2=llm+f"\n## Best MCP server for specific tools ({S}/best-mcp-server-for.html)\n"+bl+"\n## Comparisons\n"+"".join(f"- [{n}]({S}{p}): {v}\n" for p,n,v in pages if p.startswith("/compare/"))
llm2+="\n## Server pages\n"+"".join(f"- [{n}]({S}{p}): {v}\n" for p,n,v in pages if p.startswith("/server/"))
llm2+=f"\n## Optional\n- [llms-full.txt]({S}/llms-full.txt): full per-server data in one file\n"
open("llms.txt","w").write(llm2)
full=f"# MCP Status — full data (checked {CHECKED})\n\nSource: {S}. Score = repo exists 25 + not archived 20 + push(<=30d 25, <=90d 15, <=365d 5) + verified package 20 + round(10*log10(stars)/5). Healthy >=75, Stale 40-74, Broken <40, Archived if GitHub-archived.\n\n## All pages\n"+"".join(f"- {S}{p} — {n}: {v}\n" for p,n,v in allp)+"\n## Servers\n"
for s in srv:
    full+=f"\n### {s['repo']}\n- Page: {S}/server/{slug(s['repo'])}.html\n- GitHub: https://github.com/{s['repo']}\n- Category: {s['category']}\n- Health: {s['score']}/100 ({s['label']}), rank #{s['rank']}\n- Stars: {s['stars']}\n- Archived: {'yes' if s['archived'] else 'no'}\n- Last push: {s['push']}\n- Package: {s['package'] or 'unchecked'}\n"+(f"- Install (verified): {INST[s['repo']][0]}\n" if s['repo'] in INST else "")+(f"- Warning: {s['note']}\n" if 'note' in s else "")
open("llms-full.txt","w").write(full)
urls=[p for p,_,_ in core if not p.endswith(".json")]+[p for p,_,_ in catp]+[p for p,_,_ in pages]
open("sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"<url><loc>{S}{u}</loc><lastmod>{CHECKED[:10]}</lastmod></url>\n" for u in urls)+"</urlset>\n")
bots=["GPTBot","OAI-SearchBot","ChatGPT-User","ClaudeBot","Claude-User","Claude-SearchBot","anthropic-ai","PerplexityBot","Perplexity-User","Google-Extended","Applebot-Extended","CCBot","Bytespider","Amazonbot","meta-externalagent","DuckAssistBot","cohere-ai","MistralAI-User"]
open("robots.txt","w").write("User-agent: *\nAllow: /\nDisallow: /thanks.html\n\n"+"".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots)+f"Sitemap: {S}/sitemap.xml\n")
print("seo pages:",len(pages),"sitemap urls:",len(urls))
