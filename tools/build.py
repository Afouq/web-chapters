import html, re, os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import content_a
import content_b, content_c  # noqa: register chapters
CH = sorted(content_a.CH, key=lambda c: c["num"])
OUT = sys.argv[1]

def esc(s): return html.escape(s, quote=True)

def md(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return s

def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">'

def head(title, desc, root):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="{root}assets/css/style.css">
</head>
<body>
<div class="bg" aria-hidden="true"><canvas id="net"></canvas><div class="grid"></div><div class="glow g1"></div><div class="glow g2"></div>
<span class="sym s1">&lt;/&gt;</span><span class="sym s2">{{ }}</span><span class="sym s3">01</span><span class="sym s4">&lt;&gt;</span><span class="sym s5">10</span><span class="sym s6">;</span>
<div class="ghost-wire"><i></i><i></i><i></i><i></i></div></div>
'''

def nav(root, active):
    items = [("Home", "index.html", "home"), ("Chapters", "index.html#chapters", "chapters"), ("Try it Editor", "tryit.html", "tryit"), ("Resources", "resources.html", "resources")]
    links = "".join(f'<a href="{root}{h}"{" class=\"on\" aria-current=\"page\"" if k==active else ""}>{t}</a>' for t,h,k in items)
    return f'''<header class="top">
<a class="brand" href="{root}index.html"><span class="brand-mark">&lt;/&gt;</span><span>Web Development <b>I</b></span></a>
<input type="checkbox" id="menu" class="menu-toggle"><label for="menu" class="menu-btn" aria-label="Menu"><span></span><span></span><span></span></label>
<nav class="topnav">{links}</nav>
</header>
'''

def foot(root):
    return f'''<footer class="site-foot">
<p><span class="mono">&lt;footer&gt;</span> Web Development I course chapters, built from the course slides. <span class="mono">&lt;/footer&gt;</span></p>
<p class="muted">Reference: <a href="https://www.w3schools.com" target="_blank" rel="noopener">www.w3schools.com</a> · Created by Afouq</p>
</footer>
<script src="{root}assets/js/site.js"></script>
</body>
</html>
'''

# ---------- diagrams ----------
def diagram(kind):
    if kind == "server":
        return '''<div class="dg flow"><div class="node"><span class="ico">&#128187;</span>Web Browsers</div>
<div class="arrows"><span>Request &rarr;</span><span>&larr; Response</span></div><div class="node cloud"><span class="ico">&#9729;</span>Internet</div>
<div class="arrows"><span>Request &rarr;</span><span>&larr; Response</span></div><div class="node"><span class="ico">&#128421;</span>Web Servers</div></div>'''
    if kind == "wireframe":
        return '''<div class="dg wire"><div class="wf-row"><div class="wf b">Logo</div><div class="wf b grow">Navigation</div></div>
<div class="wf b">Banner</div><div class="wf-row"><div class="wf b small">Image</div><div class="wf b grow tall">Text area</div><div class="wf b small">Article</div></div>
<div class="wf b">Footer</div><p class="dg-cap">A wireframe identifies the location of the main webpage elements.</p></div>'''
    if kind in ("linear", "linear-home"):
        pages = ["Home Page", "Training module 1", "Training module 2", "Training module 3"]
        if kind == "linear":
            inner = '<span class="lk">&harr;</span>'.join(f'<div class="pg{" home" if i==0 else ""}">{p}</div>' for i,p in enumerate(pages))
            return f'<div class="dg sitemap lin">{inner}<p class="dg-cap">Linear structure</p></div>'
        inner = '<span class="lk">&harr;</span>'.join(f'<div class="pg">{p}</div>' for p in pages[1:])
        return f'<div class="dg sitemap"><div class="pg home">Home Page</div><div class="fan">&#8601; &#8595; &#8600;</div><div class="lin">{inner}</div><p class="dg-cap">Linear structure with home page links</p></div>'
    if kind == "hierarchical":
        cols = "".join(f'<div class="col"><div class="pg">Training module {i} introduction</div><span class="lk">&#8595;</span><div class="pg">Training module {i} page 1</div><span class="lk">&#8595;</span><div class="pg">Training module {i} page 2</div></div>' for i in (1,2,3))
        return f'<div class="dg sitemap"><div class="pg home">Home Page</div><div class="fan">&#8601; &#8595; &#8600;</div><div class="tree">{cols}</div><p class="dg-cap">Hierarchical structure</p></div>'
    if kind == "webbed":
        cells = ["Training module 1 page 1", "Home Page", "Training module 2 page 1", "Training module 1 introduction", "", "Training module 2 introduction", "Training module 1 page 2", "Training module 3 introduction", "Training module 2 page 2"]
        inner = "".join(f'<div class="pg{" home" if c=="Home Page" else ""}{" empty" if not c else ""}">{c}</div>' for c in cells)
        return f'<div class="dg sitemap"><div class="web">{inner}<svg class="web-lines" viewBox="0 0 300 300" preserveAspectRatio="none"><path d="M50 50 L150 50 L250 50 M50 50 L50 150 L50 250 M250 50 L250 150 L250 250 M150 50 L150 250 M50 150 L150 250 L250 150 M50 250 L150 250 L250 250 M50 50 L250 250 M250 50 L50 250"/></svg></div><p class="dg-cap">Webbed structure</p></div>'
    if kind == "structure":
        return '''<div class="dg struct"><pre class="mono">&lt;!DOCTYPE html&gt;
&lt;html&gt;
  &lt;head&gt;
    .
  &lt;/head&gt;
  &lt;body&gt;
    .
  &lt;/body&gt;
&lt;/html&gt;</pre><ul class="struct-notes"><li><b>&lt;!DOCTYPE html&gt;</b> DOCTYPE declaration</li><li><b>&lt;head&gt; ... &lt;/head&gt;</b> head element</li><li><b>&lt;body&gt; ... &lt;/body&gt;</b> body element</li><li><b>&lt;html&gt; ... &lt;/html&gt;</b> document tree</li></ul></div>'''
    if kind == "block":
        return '<div class="dg blk"><div class="blk-el">HTML Block Element</div><div class="blk-el">HTML Block Element</div><div class="blk-el">HTML Block Element</div></div>'
    if kind == "inline":
        return '<div class="dg blk"><div class="blk-el"><span class="in-el">inline Element</span> <span class="in-el">inline Element</span></div><div class="blk-el">HTML Block Element</div><div class="blk-el"><span class="in-el">inline Element</span> <span class="in-el">inline Element</span> <span class="in-el">inline Element</span></div></div>'
    if kind == "boxmodel":
        return '<div class="dg box"><div class="bm margin"><span>Margin</span><div class="bm border"><span>Border</span><div class="bm padding"><span>Padding</span><div class="bm content">CONTENT</div></div></div></div></div>'
    if kind == "semantic":
        return '<div class="dg sem"><div class="s full">&lt;header&gt;</div><div class="s full">&lt;nav&gt;</div><div class="s-row"><div class="s-col"><div class="s">&lt;section&gt;</div><div class="s">&lt;article&gt;</div></div><div class="s side">&lt;aside&gt;</div></div><div class="s full">&lt;footer&gt;</div></div>'
    if kind == "sections":
        return '<div class="dg sem"><div class="s-row"><div class="s">Header</div><div class="s grow">Navigation</div></div><div class="s wrap"><b>Article</b><div class="s">Section</div><div class="s">Section</div><div class="s">Section</div></div><div class="s full">Footer</div></div>'
    if kind == "articles":
        return '<div class="dg sem"><div class="s-row"><div class="s">Header</div><div class="s grow">Navigation</div></div><div class="s wrap"><b>Main</b><div class="s">Article</div><div class="s">Article</div><div class="s">Article</div></div><div class="s full">Footer</div></div>'
    if kind == "aside":
        art = '<div class="s-row s wrap2"><div class="s grow">Article</div><div class="s side">Aside</div></div>'
        return f'<div class="dg sem"><div class="s-row"><div class="s">Header</div><div class="s grow">Navigation</div></div><div class="s wrap"><b>Main</b>{art}{art}</div><div class="s full">Footer</div></div>'
    if kind == "devices":
        mini = '<div class="mini-site"><i class="h"></i><i></i><i></i><i class="s"></i></div>'
        return f'<div class="dg devices"><div class="dev desktop">{mini}</div><div class="dev tablet">{mini}</div><div class="dev phone">{mini}</div><p class="dg-cap">Desktops, tablets and phones</p></div>'
    raise ValueError(kind)

# ---------- blocks ----------
TRY = [0]
def block(b):
    t = b[0]
    if t == "h": return f'<h3>{md(b[1])}</h3>'
    if t == "p": return f'<p>{md(b[1])}</p>'
    if t == "ul": return "<ul class=\"pts\">" + "".join(f"<li>{md(x)}</li>" for x in b[1]) + "</ul>"
    if t == "chips": return '<div class="chips">' + "".join(f'<span class="chip">{esc(x)}</span>' for x in b[1]) + '</div>'
    if t == "table":
        th = "".join(f"<th>{md(h)}</th>" for h in b[1])
        rows = "".join("<tr>" + "".join(f"<td>{md(c)}</td>" for c in r) + "</tr>" for r in b[2])
        return f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div>'
    if t == "code":
        return f'<div class="snippet"><div class="snip-bar"><i></i><i></i><i></i><button class="copy" type="button">Copy</button></div><pre class="hl" data-lang="auto"><code>{esc(b[1])}</code></pre></div>'
    if t == "try":
        TRY[0] += 1
        return f'''<div class="tryit" id="try-{TRY[0]}">
<div class="ti-head"><span class="dots"><i></i><i></i><i></i></span><span class="ti-title">Try it Yourself: {esc(b[1])}</span>
<span class="ti-btns"><button type="button" class="run">&#9654; Run</button><button type="button" class="reset">Reset</button><button type="button" class="open">Open in editor</button></span></div>
<div class="ti-body"><div class="ti-pane ti-code"><div class="pane-label"><span class="mono">index.html</span></div><div class="editor"><pre class="hl" aria-hidden="true"><code></code></pre><textarea spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="Code editor">{esc(b[2])}</textarea></div></div>
<div class="ti-pane ti-out"><div class="pane-label"><span class="urlbar">result.html</span></div><iframe title="Result" sandbox="allow-scripts allow-modals"></iframe></div></div>
</div>'''
    if t == "diagram": return diagram(b[1])
    raise ValueError(t)

def ch_file(n): return f"ch{n:02d}.html"

def sidebar(cur):
    items = "".join(f'<a href="{ch_file(c["num"])}"{" class=\"on\"" if c["num"]==cur else ""}><span class="fi">&lt;&gt;</span>{ch_file(c["num"])}<small>{esc(c["title"])}</small></a>' for c in CH)
    return f'<aside class="explorer"><div class="ex-head">EXPLORER</div><div class="ex-folder">&#9662; chapters</div>{items}<div class="ex-folder">&#9656; assets</div></aside>'

def dl_name(c, theme=False):
    return f"Chapter_{c['num']:02d}_" + "".join(ch if ch.isalnum() else "_" for ch in c["title"]).strip("_").replace("__","_") + ("_Site_Theme" if theme else "") + ".pptx"

def dl_size(c, theme=False):
    f = os.path.join(OUT, "downloads", dl_name(c, theme))
    return f"{os.path.getsize(f)/1048576:.1f} MB" if os.path.exists(f) else ""

def chapter_page(c):
    TRY[0] = 0
    n = c["num"]
    toc = "".join(f'<li><a href="#s-{slug(num)}"><span class="mono">{num if not num.endswith(".0") else "&bull;"}</span> {esc(t)}</a></li>' for num,t,_ in c["sections"])
    secs = []
    for num, title, blocks in c["sections"]:
        label = "" if num.endswith(".0") else f'<span class="sec-num">{num}</span>'
        secs.append(f'<section class="sec" id="s-{slug(num)}"><h2>{label}{esc(title)}</h2>' + "\n".join(block(b) for b in blocks) + "</section>")
    res = "".join(f'<li><a href="{u}" target="_blank" rel="noopener"><span class="w3">W3Schools</span>{esc(t)}<span class="ext">&#8599;</span></a></li>' for t,u in c["resources"])
    prev_ = f'<a class="pn prev" href="{ch_file(n-1)}"><small>&larr; Previous</small>Chapter {n-1}</a>' if n > 1 else '<span></span>'
    next_ = f'<a class="pn next" href="{ch_file(n+1)}"><small>Next &rarr;</small>Chapter {n+1}</a>' if n < len(CH) else '<span></span>'
    intro = "".join(f"<li>{esc(x)}</li>" for x in c["intro"])
    page = head(f"Chapter {n}: {c['title']} | Web Development I", f"Chapter {n} of Web Development I: {c['title']}", "../") + nav("../", "chapters")
    page += f'''<div class="layout">{sidebar(n)}
<main class="chapter">
<header class="ch-hero glass"><div class="crumbs mono"><a href="../index.html">home</a> / chapters / {ch_file(n)}</div>
<p class="ch-kicker mono">Chapter {n:02d}</p><h1>{esc(c["title"])}</h1>
<div class="ch-in"><h2 class="in-title">In This Chapter</h2><ul class="in-list">{intro}</ul></div></header>
<nav class="toc glass" aria-label="Sections"><p class="toc-title mono">// sections</p><ol>{toc}</ol></nav>
{"".join(secs)}
<section class="sec resources" id="resources"><h2><span class="sec-num">&lt;/&gt;</span>Resources</h2><p>References: <a href="https://www.w3schools.com" target="_blank" rel="noopener">http://www.w3schools.com</a></p><ul class="res-list">{res}</ul></section>
<section class="sec download" id="download"><h2><span class="sec-num">&#8681;</span>Download Chapter</h2><div class="dl-list"><a class="dl-card glass" href="../downloads/{dl_name(c)}" download><span class="dl-ico">PPTX</span><span class="dl-txt"><b>Chapter {n}: {esc(c["title"])}</b><small>Original slides · {dl_size(c)}</small></span><span class="dl-btn">&#8681; Download</span></a>
<a class="dl-card glass theme" href="../downloads/{dl_name(c, True)}" download><span class="dl-ico">PPTX</span><span class="dl-txt"><b>Chapter {n}: {esc(c["title"])}</b><small>Site theme slides · {dl_size(c, True)}</small></span><span class="dl-btn">&#8681; Download</span></a></div></section>
<div class="pager">{prev_}{next_}</div>
</main></div>
''' + foot("../")
    return page

def index_page():
    cards = []
    for c in CH:
        topics = "".join(f"<li>{esc(x)}</li>" for x in c["intro"][:4])
        more = f'<li class="muted">+{len(c["intro"])-4} more</li>' if len(c["intro"]) > 4 else ""
        tries = sum(1 for _,_,bl in c["sections"] for b in bl if b[0]=="try")
        cards.append(f'''<a class="card glass" href="chapters/{ch_file(c["num"])}"><span class="card-num mono">{c["num"]:02d}</span>
<h3>{esc(c["title"])}</h3><ul>{topics}{more}</ul><span class="card-foot mono">{len(c["sections"])} sections{f" · {tries} Try it" if tries else ""} <span class="go">&rarr;</span></span></a>''')
    code = esc('<!DOCTYPE html>\n<html lang="en">\n<head>\n<title>Page Title</title>\n<meta charset="UTF-8">\n</head>\n<body>\n<h2>My Website</h2>\n<p>Welcome to my page</p>\n</body>\n</html>')
    page = head("Web Development I | All Chapters Online", "All Web Development I chapters online with Try it Yourself code examples.", "") + nav("", "home")
    page += f'''<main class="home">
<section class="hero">
<div class="hero-text">
<p class="kicker mono"><span class="pulse"></span> Web Development I · Chapters 1–12</p>
<h1>Learn the web <span class="grad">by building it.</span></h1>
<p class="lead">All the course chapters in one website: HTML, CSS and JavaScript, from the first webpage to forms with JavaScript. Every example from the slides can be edited and run in the browser.</p>
<div class="cta"><a class="btn primary" href="#chapters">Browse chapters</a><a class="btn ghost" href="tryit.html">&#9654; Open Try it Editor</a></div>
<div class="badges"><span class="bd html">HTML</span><span class="bd css">CSS</span><span class="bd js">JS</span></div>
</div>
<div class="hero-art" aria-hidden="true">
<div class="win code-win glass"><div class="win-bar"><span class="dots"><i></i><i></i><i></i></span><span class="mono">index.html — Web Development I</span></div>
<div class="win-body"><div class="vs-side"><span>&#128462;</span><span>&#128269;</span><span>&#9095;</span><span>&#9881;</span></div>
<div class="vs-files mono"><b>EXPLORER</b><span class="on">index.html</span><span>style.css</span><span>script.js</span></div>
<pre class="hl typing"><code>{code}</code><span class="caret"></span></pre></div></div>
<div class="win browser-win glass"><div class="win-bar"><span class="dots"><i></i><i></i><i></i></span><span class="urlbar">index.html</span></div>
<div class="preview"><h2>My Website</h2><p>Welcome to my page</p><div class="ui-boxes"><i></i><i></i><i></i></div></div></div>
<div class="win term-win glass"><div class="win-bar"><span class="dots"><i></i><i></i><i></i></span><span class="mono">terminal</span></div>
<pre class="mono term"><span class="g">$</span> git add .
<span class="g">$</span> git commit -m "chapters online"
<span class="g">$</span> git push origin main
<span class="c">&#10003; deployed to GitHub Pages</span></pre></div>
</div>
</section>

<section class="devices-band" aria-hidden="true">{diagram("devices")}</section>

<section id="chapters" class="chapters">
<div class="sec-head"><p class="mono kicker">// chapters</p><h2>All 12 chapters</h2><p class="muted">Each chapter follows its slides, with a Try it Yourself editor for the code examples and W3Schools resources.</p></div>
<div class="cards">{"".join(cards)}</div>
</section>
</main>
''' + foot("")
    return page

def tryit_page():
    start = '<!DOCTYPE html>\n<html lang="en">\n<head>\n<title>Page Title</title>\n<meta charset="UTF-8">\n</head>\n<body>\n<h2>My Website</h2>\n<p>Welcome to my page</p>\n</body>\n</html>'
    page = head("Try it Editor | Web Development I", "Write HTML, CSS and JavaScript and see the result.", "") + nav("", "tryit")
    page += f'''<main class="playground">
<div class="pg-head"><p class="mono kicker">// try it yourself</p><h1>Try it Editor</h1><p class="muted">Write HTML, CSS and JavaScript on the left and press Run to see the result.</p></div>
<div class="tryit big" id="playground">
<div class="ti-head"><span class="dots"><i></i><i></i><i></i></span><span class="ti-title">Try it Yourself</span>
<span class="ti-btns"><button type="button" class="run">&#9654; Run</button><button type="button" class="reset">Reset</button></span></div>
<div class="ti-body"><div class="ti-pane ti-code"><div class="pane-label"><span class="mono">index.html</span></div><div class="editor"><pre class="hl" aria-hidden="true"><code></code></pre><textarea spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="Code editor">{esc(start)}</textarea></div></div>
<div class="ti-pane ti-out"><div class="pane-label"><span class="urlbar">result.html</span></div><iframe title="Result" sandbox="allow-scripts allow-modals"></iframe></div></div>
</div>
</main>
''' + foot("")
    return page

def resources_page():
    groups = []
    for c in CH:
        lis = "".join(f'<li><a href="{u}" target="_blank" rel="noopener"><span class="w3">W3Schools</span>{esc(t)}<span class="ext">&#8599;</span></a></li>' for t,u in c["resources"])
        groups.append(f'<section class="res-group glass"><h2><a href="chapters/{ch_file(c["num"])}"><span class="mono">{c["num"]:02d}</span> {esc(c["title"])}</a></h2><ul class="res-list">{lis}</ul></section>')
    page = head("Resources | Web Development I", "W3Schools resources for each chapter.", "") + nav("", "resources")
    page += f'''<main class="resources-page">
<div class="pg-head"><p class="mono kicker">// resources</p><h1>Resources</h1><p class="muted">The course slides use <a href="https://www.w3schools.com" target="_blank" rel="noopener">W3Schools</a> as their reference. These are the W3Schools pages for each chapter's topics.</p></div>
<div class="res-grid">{"".join(groups)}</div>
</main>
''' + foot("")
    return page

os.makedirs(os.path.join(OUT, "chapters"), exist_ok=True)
for c in CH:
    open(os.path.join(OUT, "chapters", ch_file(c["num"])), "w").write(chapter_page(c))
open(os.path.join(OUT, "index.html"), "w").write(index_page())
open(os.path.join(OUT, "tryit.html"), "w").write(tryit_page())
open(os.path.join(OUT, "resources.html"), "w").write(resources_page())
print("built", len(CH), "chapters")
