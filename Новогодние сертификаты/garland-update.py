from pathlib import Path
import sys
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r.parent/'.tmp_price_analysis'))
from docx import Document
snow='<span class="seasonal-snow" aria-hidden="true"></span>'
for name in ['index.html','build.py']:
 p=r/name
 s=p.read_text(encoding='utf-8')
 for section in ['<section class="hero">','<section class="section" id="benefits">','<section class="section amounts" id="certificates">','<section class="section how" id="how">','<section class="section" id="faq">','<section class="final">']:
  old=section+'<div class="wrap">'
  if old+snow not in s:s=s.replace(old,old+snow)
 p.write_text(s,encoding='utf-8')
note='Дополнение новогоднего декора: после обложки еловые ветки чередуются по секциям — преимущества слева, сертификаты справа, шаги слева, вопросы справа, финальный блок слева. Между всеми основными секциями и перед подвалом размещена статичная тёплая гирлянда newyear-garland.png. Небольшие золотистые снежинки newyear-snowflake.png размещены рядом с заголовками и изображениями, в свободных полях. Декор исключён из дерева доступности, не перехватывает нажатия; на мобильных его размеры уменьшены.'
docpath=r/'ТЗ — Новогодние сертификаты СИАМ.docx'
doc=Document(docpath)
if not any(p.text.startswith('Дополнение новогоднего декора:') for p in doc.paragraphs):doc.add_paragraph(note)
doc.save(docpath)
p=r/'build.py'
s=p.read_text(encoding='utf-8')
if note not in s:s+='\n_doc.add_paragraph('+repr(note)+')\n_doc.save(_spec)\n'
p.write_text(s,encoding='utf-8')
print('Alternating decorations and snowflake markup updated.')
