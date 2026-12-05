from pathlib import Path
import sys,base64,re,zipfile,json
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r.parent/'.tmp_price_analysis'))
from PIL import Image,ImageDraw
from docx import Document
doc=Document(r/'ТЗ — Новогодние сертификаты СИАМ.docx')
for p in doc.paragraphs:
 if 'Источник данных макета — content.json' in p.text:
  p.text=p.text.replace('Источник данных макета — content.json; build.py пересобирает HTML и ТЗ.','Справочник данных макета экспортирован в content.json; тексты и данные генератора находятся в build.py, который пересобирает HTML и ТЗ.')
doc.save(r/'ТЗ — Новогодние сертификаты СИАМ.docx')
css=(r/'styles.css').read_text(encoding='utf-8')
def data_url(name):
 p=r/name
 mime={'.ttf':'font/ttf','.webp':'image/webp','.png':'image/png'}[p.suffix]
 return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
css=re.sub(r"url\((['\"])(assets/[^'\"]+)\1\)",lambda m:"url('"+data_url(m.group(2))+"')",css)
page=(r/'index.html').read_text(encoding='utf-8')
page,style_links=re.subn(r'<link\s+rel="stylesheet"\s+href="styles\.css"\s*/?>',lambda _: '<style>\n'+css+'</style>',page)
assert style_links==1
page=re.sub(r'src="(assets/[^"]+)"',lambda m:'src="'+data_url(m.group(1))+'"',page)
(r/'Макет — Новогодние сертификаты.html').write_text(page,encoding='utf-8')
left=Image.open(r/'.qa/reference-1024.png');right=Image.open(r/'.qa/tablet-1024.png')
board=Image.new('RGB',(2048,940),'white');board.paste(left,(0,40));board.paste(right,(1024,40));draw=ImageDraw.Draw(board)
draw.text((20,10),'CORPORATE REFERENCE',fill='black');draw.text((1044,10),'NEW YEAR ADAPTATION',fill='black');board.save(r/'.qa/comparison.png')
content=json.loads((r/'content.json').read_text(encoding='utf-8'))
nominals=[3500,4000,5000,6000,7000,8000,9000,10000,15000,20000]
assert [c['amount'] for c in content['cards']]==nominals
assert sum(len(c['programs']) for c in content['cards'])==29
assert all(p[2]<=c['amount'] for c in content['cards'] for p in c['programs'])
checks=json.loads((r/'.qa/checks.json').read_text(encoding='utf-8'))
assert all(v['scrollWidth']<=v['width'] and all(i['ok'] for i in v['images']) and v['descriptions']['allClosed'] and v['descriptions']['allToggle'] and v['descriptions']['count']==29 and v['keyboard'] and v['removed'] and v['nominals']==nominals for v in checks['viewports'])
assert not checks['errors']
assert len(checks['viewports'][0]['buyLinks'])==10
assert sum(e['event']=='gift_buy_click' for e in checks['viewports'][0]['buyLinks'])==9
assert sum(e['event']=='gift_inquiry_click' for e in checks['viewports'][0]['buyLinks'])==1
assert checks['viewports'][0]['fontLoaded']
expected_prices=[None if c.get('online_price') is None else {
 'amount':c['online_price'],
 'label':'Цена при покупке онлайн',
 'buttonAmount':c['online_price'],
} for c in content['cards']]
assert all(v['onlinePrices']==expected_prices and v['discountBadgeCount']==0 for v in checks['viewports'])
expected_images=[c['image'] for c in content['cards']]
assert all([i['src'] for i in v['images'] if i['src'].startswith('assets/certificate-')]==expected_images for v in checks['viewports'])
assert all(c['image_nominal'] in (None,c['amount']) for c in content['cards'])
assert sum(c['image_nominal'] is not None for c in content['cards'])==6
text='''Новогодние сертификаты СИАМ — макет и ТЗ

Открыть макет: «Макет — Новогодние сертификаты.html». Этот файл самодостаточен: изображения и шрифты встроены, интернет нужен только для переходов на сайты.
Редактируемая версия: index.html + styles.css + assets. Источник карточек, цен и кратких описаний — content.json. Генератор build.py использует python-docx и Pillow; для обычного просмотра запускать его не нужно.
ТЗ: «ТЗ — Новогодние сертификаты СИАМ.docx».
Изображения макета: desktop.png (компьютер) и mobile.png (смартфон).
В карточках — реальные фото из images/certificates. Снимки соответствуют номиналам 4 000, 5 000, 6 000, 7 000, 10 000, 20 000 ₽. Для 3 500, 8 000, 9 000, 15 000 ₽ используется фото обложки СИАМ без суммы. Сопоставление исходников сохранено в content.json (image_source, image_nominal); для просмотра и передачи достаточно облегчённых копий assets/certificate-*.webp. Оригиналы не изменены.

Основа оформления — лендинг «Корпоративным клиентам» из рабочей папки. Номиналы: 3 500, 4 000, 5 000, 6 000, 7 000, 8 000, 9 000, 10 000, 15 000, 20 000 ₽. Программы и цены — по прайсу с 10.12.2026.
Шапка, меню, подвал и самостоятельный блок вопросов удалены. Под каждой программой раскрывается краткое описание с отдельной ссылкой на полную страницу услуги. Всего 29 раскрывающихся строк; работают мышь, Enter и Space. Цели аналитики размечены, но счётчик не подключён.
Для 3 500 ₽ страница товара не найдена в каталоге: кнопка «Уточнить сертификат» ведёт на телефон +7 (343) 385-01-85. При появлении товара заменить buy и action в content.json.
Для девяти номиналов показаны цены онлайн со скидкой 7% по каталогу siam-shop.ru. Поле online_price в content.json задаёт цену онлайн, amount — полный номинал. При обновлении цены пересобрать макет.
Это локальный макет для согласования. Перед публикацией подтвердить цены, условия сертификатов и возможность покупки номиналов; снять noindex, подключить аналитику и загрузить ресурсы в Битрикс24.
'''
(r/'Прочитать.txt').write_text(text,encoding='utf-8-sig')
files=['Макет — Новогодние сертификаты.html','ТЗ — Новогодние сертификаты СИАМ.docx','desktop.png','mobile.png','index.html','styles.css','content.json','Прочитать.txt','build.py']
files += ['Доработка.txt', 'imagegen-note.txt', 'section-decor-prompt.txt', 'garland-snowflake-prompts.txt', 'design-qa.md']
with zipfile.ZipFile(r/'СИАМ — Новогодний лендинг.zip','w',zipfile.ZIP_DEFLATED) as z:
 for name in files:z.write(r/name,name)
 for p in (r/'assets').iterdir():z.write(p,'assets/'+p.name)
print('Package verified:',len(files),'files plus assets; 10 cards; 29 descriptions; 6 responsive widths; mouse/keyboard; removed chrome/FAQ; 9 purchase clicks and 1 inquiry; no JS exceptions.')
