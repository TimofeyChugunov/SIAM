from pathlib import Path
import sys
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r.parent/'.tmp_price_analysis'))
from docx import Document
for name in ['index.html','build.py','styles.css']:
    p=r/name
    text=p.read_text(encoding='utf-8').replace('assets/hero.webp','assets/hero-newyear.png')
    if name in ['index.html','build.py']:
        text=text.replace('alt="Подарочный конверт СИАМ"','alt="Подарочный конверт СИАМ с новогодними украшениями"')
    p.write_text(text,encoding='utf-8')
css=r/'styles.css'
text=css.read_text(encoding='utf-8')
if '/* New Year atmosphere */' not in text:
    text+='''
/* New Year atmosphere */
.final{background:linear-gradient(90deg,rgba(70,13,11,.96),rgba(70,13,11,.85)),url('assets/hero-newyear.png') center 22%/cover no-repeat;border-top:1px solid #c89245}
@media(max-width:650px){
 .hero{background-size:auto 320px;background-position:right bottom;padding-bottom:300px}
 .hero:before{inset:auto 0 0;height:320px;background:linear-gradient(to bottom,#281206,transparent 30%)}
 .hero-copy{background:transparent;z-index:1}
}
'''
css.write_text(text,encoding='utf-8')
note='Новогоднее оформление: обложка hero-newyear.png — адаптация фирменного изображения с хвоей, тёплой гирляндой и бордово-золотыми украшениями. Используется в первом экране, карточках и финальном блоке с затемнением. На мобильном изображение подарка расположено под текстом. Анимации и дополнительные рекламные обещания не добавлены.'
docpath=r/'ТЗ — Новогодние сертификаты СИАМ.docx'
doc=Document(docpath)
if not any(p.text.startswith('Новогоднее оформление:') for p in doc.paragraphs):
    doc.add_paragraph(note)
doc.save(docpath)
# Keep the specification update when rebuilding the document.
bp=r/'build.py'
b=bp.read_text(encoding='utf-8')
if note not in b:
    b+='\n# Holiday art direction\nfrom docx import Document as _Document\n_spec=ROOT/"ТЗ — Новогодние сертификаты СИАМ.docx"\n_doc=_Document(_spec)\n_doc.add_paragraph('+repr(note)+')\n_doc.save(_spec)\n'
bp.write_text(b,encoding='utf-8')
print('Holiday image, responsive layout and specification updated.')
