from pathlib import Path
root=Path(__file__).resolve().parent
html=(root.parent/'site/dia-learn.html').read_text(encoding='utf-8')
html=html.replace('<span id="remaining">','<a href="/logout">Sign out</a><span id="remaining">')
(root/'private').mkdir(exist_ok=True)
(root/'private/course.html').write_text(html,encoding='utf-8')
