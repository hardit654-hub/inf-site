"""Добавляет переключатель светлой/тёмной темы на самостоятельные страницы (контрольные, демоверсия).
Запуск из корня репозитория: python3 tools/theme_inject.py   (повторный запуск ничего не меняет).
Тема хранится в localStorage "theme" — так же, как на главной, в курсах, кабинете и экзамене."""
import re, sys
FILES = ["site/kr1.html", "src/kr1/index.html", "site/kr2.html", "site/kr3.html", "src/kr3/index.html", "site/kr4.html", "src/kr4/index.html", "site/ege-demo-site/index.html"]
MARK = "<!--theme-switch-->"
EARLY = MARK + '<script>try{var t=localStorage.getItem("theme");if(t==="dark"||t==="light")document.documentElement.setAttribute("data-theme",t)}catch(e){}</script>'
BODY = '''<style>
.thb{position:fixed;top:max(12px,env(safe-area-inset-top,0px));right:max(12px,env(safe-area-inset-right,0px));z-index:60;width:40px;height:40px;border-radius:10px;border:1px solid #c9d4e1;background:#fff;color:#18263a;display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0;box-shadow:0 1px 4px #0002}
.thb svg{width:20px;height:20px}
:root[data-theme="dark"] .thb{background:#1f2937;color:#e4eaf3;border-color:#3a4658}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .thb{background:#1f2937;color:#e4eaf3;border-color:#3a4658}}
.thb:focus-visible{outline:2px solid #5b84ff;outline-offset:2px}
@media print{.thb{display:none}}
</style>
<button class="thb" id="thb" type="button" aria-label="Переключить тему"></button>
<script>
(function(){
  var b=document.getElementById("thb"),root=document.documentElement;
  var SUN='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></svg>';
  var MOON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
  function isDark(){return root.dataset.theme?root.dataset.theme==="dark":matchMedia("(prefers-color-scheme: dark)").matches}
  function paint(){var d=isDark();b.innerHTML=d?SUN:MOON;b.title=d?"Светлая тема":"Тёмная тема"}
  b.onclick=function(){var t=isDark()?"light":"dark";root.dataset.theme=t;try{localStorage.setItem("theme",t)}catch(e){}paint()};
  paint();
})();
</script>
''' + MARK
changed = 0
for f in FILES:
    try: s = open(f, encoding="utf-8").read()
    except FileNotFoundError: print("нет файла", f); continue
    if MARK in s: print("уже есть", f); continue
    if "<body>" in s: s = s.replace("<body>", "<body>" + EARLY, 1)
    elif re.search(r"<body[^>]*>", s): s = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + EARLY, s, 1)
    else: print("нет <body>", f); continue
    if "</body>" not in s: print("нет </body>", f); continue
    i = s.rindex("</body>"); s = s[:i] + BODY + "\n" + s[i:]
    open(f, "w", encoding="utf-8").write(s); changed += 1; print("добавлено", f)
print("изменено файлов:", changed)
