"""Делает из собранной главы страницу для чтения и открывает её в браузере: обе книги, переключатель, оглавление.

Страница самодостаточная, в сеть не ходит. Запуск: python tools/preview.py 001 [--no-open]
"""
import html, os, re, subprocess, sys

from paths import STORE

sys.stdout.reconfigure(encoding="utf-8")
CSS = """
:root{--bg:#fbf8f2;--fg:#2a2622;--dim:#8a8178;--line:#e4ddd1;--accent:#8a5a2b}
@media(prefers-color-scheme:dark){:root{--bg:#1b1916;--fg:#ddd5c8;--dim:#8b8377;--line:#37322b;--accent:#d3a06a}}
*{box-sizing:border-box}a{color:var(--accent)}body{margin:0;background:var(--bg);color:var(--fg);font:19px/1.65 Georgia,'PT Serif',serif}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);z-index:2}
nav{max-width:44rem;margin:auto;padding:.6rem 1rem;display:flex;gap:.5rem;flex-wrap:wrap;align-items:center;font:15px system-ui,sans-serif}
button{font:inherit;color:var(--fg);background:none;border:1px solid var(--line);border-radius:.5rem;padding:.35rem .8rem;cursor:pointer}
button[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:var(--bg)}
main{max-width:44rem;margin:auto;padding:1.5rem 1rem 6rem}section[hidden]{display:none}
h1{font-size:1.7rem;line-height:1.25}h2{font-size:1.25rem;margin:2.4rem 0 .6rem;scroll-margin-top:4.5rem}
blockquote{margin:1.2rem 0;padding:.1rem 0 .1rem 1.2rem;border-left:3px solid var(--accent)}
code{font:.72rem system-ui,sans-serif;color:var(--dim)}.t{font:.75rem system-ui,sans-serif;color:var(--dim)}
.plain code{display:none}em{color:var(--accent)}details{margin:1rem 0;font-size:.95rem}details a{color:inherit;text-decoration:none;display:block;padding:.1rem 0}
"""
JS = """
const b=[...document.querySelectorAll('[data-book]')],s=[...document.querySelectorAll('section')],key='glava-'+document.title;
const pos=JSON.parse(localStorage.getItem(key)||'{}');let now;
function show(n){now=n;s.forEach(x=>x.hidden=x.id!==n);b.forEach(x=>x.setAttribute('aria-pressed',x.dataset.book===n));scrollTo(0,pos[n]||0);pos.now=n}
b.forEach(x=>x.onclick=()=>show(x.dataset.book));
document.querySelector('#adr').onclick=e=>{const on=document.body.classList.toggle('plain');e.target.setAttribute('aria-pressed',!on)};
addEventListener('scroll',()=>{pos[now]=scrollY;localStorage.setItem(key,JSON.stringify(pos))},{passive:true});show(pos.now||'b1');
"""


def render(path):
    # [TESTED: 2026-12-24 · 74 ссылки в 003, testcases/reports/2026-12-24_003.md]
    # Не разрываем тег h2 перед id, иначе длинный заголовок выпадает из оглавления.
    r = subprocess.run(["pandoc", "--wrap=none", "-f", "markdown+hard_line_breaks-smart", "-t", "html", str(path)], capture_output=True, text=True, encoding="utf-8", check=True)
    return re.sub(r"\[(\d\d:\d\d:\d\d)\]", r'<span class="t">\1</span>', r.stdout)


def main():
    sid = sys.argv[1]
    one, two = (render(STORE / "book" / d / f"{sid}.md") for d in ("1-transcripts", "2-konspekt"))
    toc = "".join(f'<a href="#{i}">{t}</a>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', two, re.S))
    two = two.replace("</h1>", f"</h1><details><summary>Оглавление</summary>{toc}</details>", 1)
    title = html.escape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", one, re.S).group(1)))
    out = STORE / "preview" / f"{sid}.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(f"""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS}</style>
<body><header><nav><button data-book="b1">Книга 1, сырая</button><button data-book="b2">Книга 2, для чтения</button><button id="adr" aria-pressed="true">Адреса</button></nav></header>
<main><section id="b1">{one}</section><section id="b2" hidden>{two}</section></main><script>{JS}</script></body></html>""", encoding="utf-8")
    print(out)
    if "--no-open" not in sys.argv:
        os.startfile(out)


if __name__ == "__main__":
    main()
