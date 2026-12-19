"""Build the offline comparison gallery after lineup.py and the detail renders."""
from base64 import b64encode
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
html = '''<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ГР–07 · От R01 до R11</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:22px 3%;max-width:1600px;background:#101516;color:#e6e9e5;font:17px/1.48 Arial,sans-serif}header,footer,.controls{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}header,footer,small,figcaption,label,button,select{font:14px/1.4 monospace;letter-spacing:.04em}header,footer{border-block:1px solid #455050;padding:15px 0}small,b,header{color:#efbd72}h1{font-size:clamp(33px,4.4vw,68px);letter-spacing:-.045em;line-height:1.03;margin:28px 0 14px}h2{letter-spacing:-.04em;font-size:clamp(26px,3vw,42px);line-height:1.1;margin:12px 0 18px}p{max-width:810px;color:#bdc8c6;margin:10px 0 20px}section{padding:28px 0;border-top:1px solid #455050;margin-top:26px}img{display:block;width:100%;height:auto}figure{margin:0;min-width:0}figcaption{color:#afc4c1;padding:12px 0}.track{overflow:auto;border:1px solid #35413e}.wide img{width:3300px;max-width:none}button,select{cursor:pointer;color:#efbd72;background:#1d2727;border:1px solid #697470;padding:8px 12px}button:hover,button[aria-pressed=true]{color:#111819;background:#efbd72}.controls{margin:16px 0}.compare{max-width:820px;margin:auto;display:grid;grid-template-columns:1fr 1fr;gap:12px}.crop{overflow:hidden;position:relative;aspect-ratio:400/650}.crop img{position:absolute;top:-9.846154%;width:1100%;max-width:none}.crop i{position:absolute;bottom:7px;left:8px;background:#111a1a;color:#efbd72;padding:4px 10px;font:18px monospace}.compare label{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.compare select{flex:1}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.detail{max-width:1100px;margin:auto}.skins{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}.portrait{max-width:600px;margin:auto}summary{cursor:pointer;color:#efbd72;padding:12px 0}
@media(max-width:650px){body{font-size:15px}.track img{min-width:1260px}.wide img{min-width:2600px;width:2600px}.grid{grid-template-columns:1fr}.compare{gap:6px}figcaption,header,label,small{font-size:12px}.crop i{font-size:12px}.compare label{gap:4px}button,select{padding:7px}}
</style><header><span>GROENNERLAND　/　ГР–07</span><span>R01 — R11　·　2036</span></header>
<h1>Одиннадцать ревизий ГР–07</h1>
<p>Все модели построены по исходным GLB. Одна ортографическая камера, один масштаб, одинаковый свет. Разница в росте сохранена.</p>
<div class="controls"><small>01　/　ОБЩИЙ РЯД</small><button id="zoom" aria-pressed="false">Увеличить ряд</button></div>
<div id="track" class="track" tabindex="0"><img id="strip" src="@R01_R11_lineup" alt="Все версии от R01 до R11 в одной строке"></div>
<section><small>02　/　СРАВНЕНИЕ</small><h2>Выберите две модели</h2>
<div class="compare"><label>Слева <select id="before"></select></label><label>Справа <select id="after"></select></label>
<div class="crop"><img alt="Левая модель"><i></i></div><div class="crop"><img alt="Правая модель"><i></i></div></div>
</section><section><small>03　/　ПРОПОРЦИИ</small><h2>Ноги и руки</h2>
<p>В R11 оси коленей подняты на 6 см, локтей на 3 см и запястий на 4 см. Рост остался 237,81 см. В верхнем ряду — базовая стойка. Ниже — постановка по рисунку, углы суставов в версиях различаются.</p>
<img src="@LIMBS_R11" alt="Арт, R10 и R11 в постановке">
<div class="grid detail"><figure><img src="@legs" alt="Поножи и колени"><figcaption>01　/　Бедро, колено и поножи</figcaption></figure><figure><img src="@boot" alt="Механика стопы"><figcaption>02　/　Шарнир голеностопа и пластины подъёма</figcaption></figure><figure><img src="@gauntlet" alt="Предплечье и кисть"><figcaption>03　/　Манжета, кисть и локтевой узел</figcaption></figure><figure><img src="@shoulders" alt="Открытые плечевые опоры"><figcaption>04　/　Крепление наплечника</figcaption></figure></div></section>
<section><small>04　/　ШЛЕМ</small><h2>Переход купола в поля</h2><div class="grid detail"><figure><img src="@R10_low" alt="Шлем R10"><figcaption>R10　/　Исходный профиль</figcaption></figure><figure><img src="@helmet_low" alt="Шлем R11"><figcaption>R11　/　Переходное ребро, крепёж и износ</figcaption></figure></div>
<details><summary>Ещё четыре ракурса</summary><img class="detail" src="@helmet_views" alt="Шлем с четырёх сторон"></details></section>
<section><small>05　/　ОКРАСКИ</small><h2>Полный рост</h2><div class="skins"></div><div class="grid detail"><figure><img src="@art" alt="Художественный ориентир"><figcaption>Исходный арт · не рендер</figcaption></figure><figure><img id="shot" src="@stance" alt="Рендер R11"><figcaption id="name">R11 · Поза с арта</figcaption></figure></div></section>
<section><small>06　/　ПРОВЕРКИ</small><h2>Подвижность сегментов</h2><img src="@poses" alt="Четыре пробы движения"><p>53 292 треугольника, 47 костей, 16 физических секций. Выше показаны проекции SMD. Проверка сетки не заменяет сборку StudioMDL и испытание физики в Garry’s Mod.</p></section>
<footer><span>ГР–07　/　R11</span><span>Журнал: REVISIONS.md</span></footer>
<script>
const strip=document.querySelector('#strip'),zoom=document.querySelector('#zoom');
zoom.onclick=()=>{const wide=document.querySelector('#track').classList.toggle('wide');zoom.setAttribute('aria-pressed',String(wide));zoom.textContent=wide?'Уместить ряд':'Увеличить ряд'};
document.querySelectorAll('select').forEach((select,i)=>{
  const crop=document.querySelectorAll('.crop')[i], img=crop.querySelector('img');img.src=strip.src;
  for(let j=1;j<=11;j++)select.add(new Option('R'+String(j).padStart(2,'0'),j));
  select.value=i?11:10;
  select.onchange=()=>{img.style.left=(-100*select.selectedIndex)+'%';crop.querySelector('i').textContent=select.selectedOptions[0].text};select.onchange();
});
const shot=document.querySelector('#shot'), images=[shot.src,'@studio','@woodland','@urban','@winter','@steppe','@industrial','@ceremony','@side','@rear'];
['Поза с арта','Студия','Лес','Город','Зима','Степь','Промышленный','Парадный','Профиль','Спина'].forEach((name,i)=>{
 const btn=document.createElement('button');btn.textContent=name;btn.setAttribute('aria-pressed',String(!i));btn.onclick=()=>{document.querySelectorAll('.skins button').forEach(el=>el.setAttribute('aria-pressed',String(el===btn)));shot.src=images[i];document.querySelector('#name').textContent='R11 · '+name};document.querySelector('.skins').append(btn);
});
</script></html>'''


def embed(match):
    name=match.group(1)
    path=root/('art/GR_210_Woodland.jpg' if name=='art' else f'preview/{name}.jpg')
    return 'data:image/jpeg;base64,'+b64encode(path.read_bytes()).decode('ascii')


if __name__=='__main__':
    (root/'GR07.html').write_text(re.sub(r'@([\w]+)(?=["\'])',embed,html),encoding='utf8')
