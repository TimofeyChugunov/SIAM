from pathlib import Path
import sys
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r.parent/'.tmp_price_analysis'))
from docx import Document
changes={
 '<div><h2>Подарок, в котором':'<div><p class="section-kicker">Тёплые пожелания близким</p><h2>Подарок, в котором',
 'От суммы — к впечатлениям':'Новогодние подарки с заботой',
 '<div class="wrap"><h2>Три шага до приятного подарка':'<div class="wrap"><p class="section-kicker">В предвкушении праздника</p><h2>Три шага до приятного подарка',
 '<div class="faq-wrap"><h2>Перед тем как подарить':'<div class="faq-wrap"><p class="section-kicker">Подарок без лишних хлопот</p><h2>Перед тем как подарить',
 '<div>СИАМ · Екатеринбург<p>Тайские практики и SPA-программы</p>':'<div>СИАМ · Екатеринбург<p>С теплом и заботой в Новый год</p>',
}
for name in ['index.html','build.py']:
 p=r/name
 s=p.read_text(encoding='utf-8')
 for old,new in changes.items():s=s.replace(old,new)
 p.write_text(s,encoding='utf-8')
note='Сквозное новогоднее оформление: небольшие хвойные композиции newyear-sprig.png в верхних полях светлых секций; кремовые и шампань фоны, тонкие золотые рамки карточек и разделители, тёмно-зелёный акцент в шагах и подвале. Перед заголовками добавлены короткие праздничные подписи. На смартфонах декор уменьшен до 150 px и размещён выше текста; не перекрывает контент и не перехватывает нажатия. Сохранены спокойный ритм страницы, читабельность цен и существующая логика покупки.'
docpath=r/'ТЗ — Новогодние сертификаты СИАМ.docx'
doc=Document(docpath)
if not any(p.text.startswith('Сквозное новогоднее оформление:') for p in doc.paragraphs):doc.add_paragraph(note)
doc.save(docpath)
p=r/'build.py'
s=p.read_text(encoding='utf-8')
if note not in s:s+='\n_doc.add_paragraph('+repr(note)+')\n_doc.save(_spec)\n'
p.write_text(s,encoding='utf-8')
print('Full-page seasonal styling and specification updated.')
