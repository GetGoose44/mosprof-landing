#!/usr/bin/env python3
"""Страницы услуг по макету Насти «Услуги (раскрывающаяся карточка каждой услуги)», 02.12.2026.

Берёт шапку, стили, форму и футер из services.html, данные программ — из tools/programs.json
(разобран из Word-файла Насти «Таблицы программ»), и пишет uslugi-<slug>.html в корень сайта.
Запуск: python3 tools/build_services.py
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / 'services.html').read_text(encoding='utf-8')
DATA = json.loads((ROOT / 'tools' / 'programs.json').read_text(encoding='utf-8'))

SERVICES = [
    # slug, заголовок (как на плитке), картинка, ключ данных
    ('ohrana-truda', 'Охрана труда, высота и ОЗП', 'assets/img/services/ohrana-truda.webp', 'ohrana'),
    ('pozharnaya', 'Пожарная безопасность', 'assets/img/services/pozharnaya.webp', 'pozhar'),
    ('transportnaya', 'Транспортная безопасность', 'assets/img/services/transport.webp', 'transport'),
    ('elektrobezopasnost', 'Электробезопасность и тепловые энергоустановки', 'assets/img/services/elektro.webp', 'elektro'),
    ('rabochie-professii', 'Рабочие профессии', 'assets/img/services/rabochie.webp', 'rabochie'),
    ('promyshlennaya', 'Промышленная безопасность', 'assets/img/services/promyshlennaya.webp', 'prom'),
    ('go-chs', 'Гражданская оборона и ЧС', 'assets/img/services/go-chs.webp', 'go-chs'),
    ('ekologicheskaya', 'Экологическая безопасность', 'assets/img/services/eko.webp', 'eko'),
]

DOCS = [  # фото документов с доски Насти — листаются в блоке «Сведения о прохождении обучения»
    ('udostoverenie', 'Удостоверение о повышении квалификации'),
    ('diplom', 'Диплом о профессиональной переподготовке'),
    ('svidetelstvo', 'Свидетельство о профессии рабочего'),
    ('protokol', 'Протокол проверки знаний'),
    ('udostoverenie-razvorot', 'Удостоверения'),
    ('diplom-oblozhka', 'Диплом о профессиональной переподготовке'),
    ('svidetelstvo-oblozhka', 'Свидетельство о профессии рабочего'),
]
ROOMS = [
    ('class-1', 'Учебная аудитория'), ('class-2', 'Учебная аудитория'), ('class-3', 'Аудитория с проектором'),
    ('door', 'Учебные аудитории, 2 этаж'), ('projector', 'Проектор в аудитории'),
]
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
CHEV_L = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg>'
CHEV_R = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>'

CSS = """
  /* ---------- страница услуги (макет Насти 02.12) ---------- */
  .svc-detail-grid{ display:grid; grid-template-columns:1.05fr 1fr; gap:48px; align-items:center; }
  .svc-detail-grid h1{ font-size:clamp(28px,3.6vw,44px); font-weight:800; line-height:1.12; margin:0 0 18px; }
  .svc-detail-copy p{ margin:0 0 10px; font-size:15.5px; color:var(--text-mid); max-width:56ch; }
  .svc-detail-copy ul{ margin:0 0 12px; padding-left:18px; font-size:15.5px; color:var(--text-mid); }
  .svc-detail-copy li{ margin-bottom:4px; }
  .svc-detail-copy .btn{ margin-top:12px; }
  .svc-detail-art{ border-radius:22px; background:var(--surface); border:1px solid var(--line); box-shadow:var(--shadow);
    min-height:340px; display:flex; align-items:center; justify-content:center; padding:28px; }
  .svc-detail-art img{ max-width:88%; max-height:300px; object-fit:contain; }
  @media (max-width:900px){ .svc-detail-grid{ grid-template-columns:1fr; gap:28px; } .svc-detail-art{ min-height:240px; } }

  .prog-wrap{ background:var(--surface); border:1px solid var(--line); border-radius:22px; overflow:hidden; box-shadow:var(--shadow); }
  .prog-table{ width:100%; border-collapse:collapse; font-size:14.5px; }
  .prog-table th{ text-align:left; font-weight:700; font-size:13px; text-transform:uppercase; letter-spacing:.04em;
    color:var(--accent-ink); background:var(--accent); padding:14px 18px; }
  .prog-table td{ padding:13px 18px; border-top:1px solid var(--line); vertical-align:top; color:var(--text-mid); line-height:1.45; }
  .prog-table tbody tr:nth-child(even) td{ background:color-mix(in srgb, var(--surface-raised) 45%, var(--surface)); }
  .prog-table td.prog-hours{ white-space:nowrap; font-family:'JetBrains Mono',monospace; font-size:13.5px; color:var(--text-hi); font-weight:700; }
  .prog-table td.prog-code{ white-space:nowrap; font-family:'JetBrains Mono',monospace; font-size:13.5px; color:var(--text-hi); font-weight:700; }
  .prog-table td.prog-num{ width:48px; color:var(--text-low); font-family:'JetBrains Mono',monospace; font-size:13px; }
  .prog-table tr.prog-group td{ background:var(--surface-raised) !important; color:var(--text-hi); font-weight:800; font-size:13.5px;
    text-transform:uppercase; letter-spacing:.03em; padding-block:12px; }
  .prog-table tr.prog-note td{ color:var(--text-hi); font-weight:600; font-style:italic; }
  .prog-sub{ margin:44px 0 18px; font-size:clamp(20px,2.4vw,26px); font-weight:800; }
  @media (max-width:700px){
    .prog-table thead{ display:none; }
    .prog-table, .prog-table tbody, .prog-table tr, .prog-table td{ display:block; width:100%; }
    .prog-table tr{ border-top:1px solid var(--line); padding:12px 16px; }
    .prog-table td{ border:none; padding:2px 0; }
    .prog-table tr.prog-group{ padding:0; }
    .prog-table tr.prog-group td{ padding:12px 16px; }
    .prog-table td.prog-hours, .prog-table td.prog-code{ display:inline-block; width:auto; margin-right:14px; }
    .prog-table td.prog-doc{ font-size:13.5px; color:var(--text-low); }
    .prog-table td.prog-num{ display:inline-block; width:auto; margin-right:10px; }
  }

  .docs-card{ display:grid; grid-template-columns:1.15fr 1fr; gap:36px; align-items:center; background:var(--surface);
    border:1px solid var(--line); border-radius:22px; padding:36px; box-shadow:var(--shadow); }
  .docs-card h2{ font-size:clamp(22px,2.6vw,30px); font-weight:800; line-height:1.2; margin:0 0 16px; }
  .docs-card p{ margin:0 0 12px; color:var(--text-mid); font-size:15px; }
  .docs-card ul{ margin:0 0 14px; padding-left:20px; color:var(--text-mid); font-size:15px; }
  .docs-card li{ margin-bottom:5px; }
  .docs-card li::marker{ color:var(--cta); }
  .docs-card .slider{ padding:0; }
  .docs-card .slides{ height:340px; }
  @media (max-width:900px){ .docs-card{ grid-template-columns:1fr; padding:24px 20px; } .docs-card .slides{ height:280px; } }

  .delivery{ display:grid; grid-template-columns:1.1fr 1.4fr; gap:28px; align-items:center; background:var(--form-bg); color:var(--form-ink);
    border-radius:22px; padding:30px 36px; }
  .delivery h2{ font-size:clamp(20px,2.2vw,24px); font-weight:800; margin:0 0 10px; color:var(--form-ink); }
  .delivery p{ margin:0; font-size:14.5px; opacity:.85; }
  .delivery-ways{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; text-align:center; }
  .delivery-way{ display:flex; flex-direction:column; gap:10px; align-items:center; }
  .delivery-name{ font-family:'Unbounded',sans-serif; font-weight:800; font-size:17px; letter-spacing:.01em; white-space:nowrap; }
  .delivery-way small{ font-size:12.5px; opacity:.75; border-top:1px solid rgba(247,245,240,.35); padding-top:8px; width:100%; }
  @media (max-width:820px){ .delivery{ grid-template-columns:1fr; padding:24px 20px; } .delivery-name{ font-size:15px; } }
  .delivery > *{ min-width:0; }
  @media (max-width:560px){ .delivery-ways{ grid-template-columns:1fr; gap:16px; } .delivery-name{ white-space:normal; } }

  .rooms{ position:relative; }
  .rooms-track{ display:flex; gap:16px; overflow-x:auto; scroll-snap-type:x mandatory; scrollbar-width:none; }
  .rooms-track::-webkit-scrollbar{ display:none; }
  .room{ flex:0 0 calc((100% - 32px)/3); min-width:240px; margin:0; scroll-snap-align:start; }
  .room img{ width:100%; aspect-ratio:4/3; object-fit:cover; border-radius:16px; display:block; }
  .room figcaption{ margin-top:8px; font-size:13.5px; color:var(--text-low); }
  .rooms .exp-prev{ left:-18px; } .rooms .exp-next{ right:-18px; }
  .rooms .exp-nav{ top:42%; }
  @media (max-width:700px){ .room{ flex-basis:78%; } .rooms .exp-nav{ display:none; } }
"""

SCRIPT = """<script>
  // Фото документов: листаются сами, точки переключают вручную.
  (function(){
    var slides = [].slice.call(document.querySelectorAll('.docs-card .slide'));
    var dots = [].slice.call(document.querySelectorAll('.docs-card .dot'));
    var cur = 0, timer;
    function show(n){
      cur = (n + slides.length) % slides.length;
      slides.forEach(function(s, i){ s.classList.toggle('is-active', i === cur); });
      dots.forEach(function(d, i){ d.setAttribute('aria-current', i === cur ? 'true' : 'false'); });
    }
    function auto(){
      clearInterval(timer);
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      timer = setInterval(function(){ show(cur + 1); }, 3500);
    }
    dots.forEach(function(d, i){ d.addEventListener('click', function(){ show(i); auto(); }); });
    auto();
  })();
  // Фото аудиторий: стрелки прокручивают на одну карточку.
  (function(){
    var track = document.getElementById('roomsTrack');
    if (!track) return;
    function step(dir){ var card = track.querySelector('.room'); track.scrollBy({ left: dir * (card.offsetWidth + 16), behavior: 'smooth' }); }
    document.querySelector('.rooms .exp-prev').addEventListener('click', function(){ step(-1); });
    document.querySelector('.rooms .exp-next').addEventListener('click', function(){ step(1); });
  })();
</script>"""

e = lambda s: html.escape(s, quote=True)


def is_note(title):
    return bool(re.match(r'(и\s+)?(другие|остальные)\b', title, re.I))


def group_title(title):
    t = title.strip()
    if t.isupper():
        t = t.capitalize()
    t = t.replace('«в»', '«В»')
    return t


def programs_table(groups):
    rows = []
    for g in groups:
        t = g['title']
        if t and is_note(t):
            rows.append(f'<tr class="prog-note"><td colspan="3">{e(group_title(t))}</td></tr>')
            continue
        if t:
            rows.append(f'<tr class="prog-group"><td colspan="3">{e(group_title(t))}</td></tr>')
        for name, hours, doc in g['rows']:
            rows.append(f'<tr><td class="prog-name">{e(name)}</td><td class="prog-hours">{e(hours)}</td><td class="prog-doc">{e(doc)}</td></tr>')
    return ('<div class="prog-wrap"><table class="prog-table"><thead><tr><th>Наименование программы</th><th>Объём часов</th>'
            '<th>Итоговый документ</th></tr></thead><tbody>\n' + '\n'.join(rows) + '\n</tbody></table></div>')


def areas_table(areas):
    rows = []
    for a in areas:
        rows.append(f'<tr class="prog-group"><td colspan="3">{e(a["title"])}</td></tr>')
        for num, name, code in a['rows']:
            rows.append(f'<tr><td class="prog-num">{e(num)}</td><td class="prog-name">{e(name)}</td><td class="prog-code">{e(code)}</td></tr>')
    return ('<div class="prog-wrap"><table class="prog-table"><thead><tr><th>№</th><th>Область аттестации</th><th>Шифр</th></tr></thead><tbody>\n'
            + '\n'.join(rows) + '\n</tbody></table></div>')


def slider(items, folder):
    slides = []
    for i, (f, cap) in enumerate(items):
        cls = 'slide is-active' if i == 0 else 'slide'
        slides.append(f'<figure class="{cls}"><img src="assets/img/{folder}/{f}.webp" alt="{e(cap)}" loading="lazy"><figcaption>{e(cap)}</figcaption></figure>')
    dots = ''.join(f'<button class="dot" aria-label="Фото {i + 1}"{" aria-current=\"true\"" if i == 0 else ""}></button>' for i in range(len(items)))
    return f'<div class="slider"><div class="slides">{"".join(slides)}</div><div class="dots">{dots}</div></div>'


def page(slug, title, art, key):
    d = DATA[key]
    head, rest = SRC.split('<main>', 1)
    tail = rest[rest.index('<section id="svc-form"'):]
    tail = tail[:tail.index('<script>')] + SCRIPT + '\n\n</body>\n</html>\n'
    head = head.replace('<title>Услуги — Московский профессионал</title>', f'<title>{e(title)} — Московский профессионал</title>')
    head = head.replace('</style>', CSS + '</style>', 1)
    extra = ''
    if d.get('areas'):
        extra = (f'\n      <h2 class="prog-sub">Области аттестации Ростехнадзора</h2>\n      '
                 f'<p class="lede" style="margin:-6px 0 18px;">По Приказу Ростехнадзора от 09.08.2023 № 285.</p>\n      {areas_table(d["areas"])}')
    rooms = ''.join(f'<figure class="room"><img src="assets/img/photos/{f}.webp" alt="{e(c)}" loading="lazy"><figcaption>{e(c)}</figcaption></figure>' for f, c in ROOMS)
    main = f"""<main>
  <section class="svc-hero">
    <div class="wrap">
      <a href="services.html#all" class="back-link">← Все услуги</a>
      <div class="svc-detail-grid">
        <div class="svc-detail-copy">
          <p class="eyebrow">Учебный центр</p>
          <h1>{e(title)}</h1>
          <p>Официальный учебный центр с лицензией и аккредитацией Минтруда по охране труда.</p>
          <p>Обучаем так, как удобно вашему бизнесу:</p>
          <ul>
            <li><b>Дистанционно</b> на нашей платформе — без отрыва от производства.</li>
            <li><b>С выездом преподавателя</b> на ваш объект или склад.</li>
          </ul>
          <p>Выдаём легитимные удостоверения и документы, которые проходят любые проверки.</p>
          <a href="#svc-form" class="btn btn-solid">Оставить заявку {ARROW}</a>
        </div>
        <div class="svc-detail-art"><img src="{art}" alt="" loading="eager"></div>
      </div>
    </div>
  </section>

  <section id="programs" style="padding-top:24px;">
    <div class="wrap">
      <div class="section-head"><h2>Программы обучения</h2></div>
      {programs_table(d['groups'])}{extra}
    </div>
  </section>

  <section style="padding-top:8px;">
    <div class="wrap">
      <div class="docs-card">
        <div>
          <!-- TODO(Настя): уточнить формулировку про ФРДО -->
          <h2>Сведения о прохождении обучения и проверки знаний вносятся в реестр обученных лиц Минтруда России или ФРДО</h2>
          <p>В зависимости от выбранной программы после обучения вы получите один из следующих документов:</p>
          <ul>
            <li>удостоверение о повышении квалификации;</li>
            <li>диплом о профессиональной переподготовке;</li>
            <li>протокол проверки знания требований охраны труда.</li>
          </ul>
          <p>Процедура официального оформления документации занимает 3–5 дней. Поэтому выдача необходимых документов за 1 день может быть лишь их фальсификацией.</p>
          <p>По окончании курсов по охране труда слушатели получают комплект нормативно-правовых справочных сведений.</p>
        </div>
        {slider(DOCS, 'docs')}
      </div>
    </div>
  </section>

  <section style="padding-top:8px;">
    <div class="wrap">
      <div class="delivery">
        <div>
          <h2>Доставка с отслеживанием</h2>
          <p>Получайте документы и оборудование удобным способом. Оформим заказ самостоятельно. Просто будьте на связи — обязательно заберите заказ!</p>
        </div>
        <div class="delivery-ways">
          <div class="delivery-way"><span class="delivery-name">Почта России</span><small>За наш счёт</small></div>
          <div class="delivery-way"><span class="delivery-name">Dostavista</span><small>&nbsp;</small></div>
          <div class="delivery-way"><span class="delivery-name">СДЭК</span><small>Оплачивается клиентом</small></div>
        </div>
      </div>
    </div>
  </section>

  <section style="padding-top:8px;">
    <div class="wrap">
      <div class="section-head"><h2>Наши аудитории</h2></div>
      <div class="rooms">
        <button class="exp-nav exp-prev" aria-label="Назад">{CHEV_L}</button>
        <div class="rooms-track" id="roomsTrack">{rooms}</div>
        <button class="exp-nav exp-next" aria-label="Вперёд">{CHEV_R}</button>
      </div>
    </div>
  </section>

  """
    out = head + main + tail
    (ROOT / f'uslugi-{slug}.html').write_text(out, encoding='utf-8')
    return f'uslugi-{slug}.html'


# ---------- страницы «под ключ» без таблиц (тексты Насти с доски, 03.12) ----------
TEXT_PAGES = [
    ('rostekhnadzor', 'Ростехнадзор под ключ', 'assets/img/icons/dir-rostekhnadzor.webp', """
          <p>Сдача экзаменов в Ростехнадзоре по промышленной и электробезопасности <b>под ключ</b>.</p>
          <p>Забираем всю бюрократию на себя: сами регистрируем, готовим и сопровождаем сотрудников до получения протоколов.</p>
          <p>Форматы, которые не останавливают производство:</p>
          <ul>
            <li><b>Дистанционно</b> — без отрыва от работы и поездок в территориальные управления.</li>
            <li><b>Очно</b> — с полным сопровождением и разбором ваших реальных рабочих кейсов.</li>
          </ul>
          <p>Выдаём официальные протоколы, которые без вопросов принимают любые инспекторы.</p>
          <p>Оставьте заявку — рассчитаем стоимость и сроки для вашей группы.</p>"""),
    ('nok', 'Прохождение НОК', 'assets/img/icons/dir-consulting.webp', """
          <p>Независимая оценка квалификации (НОК) по строительству, проектированию и изысканиям <b>под ключ</b>.</p>
          <p>Забираем всю бюрократию на себя: сами подаём заявки, готовим специалистов и сопровождаем до получения свидетельства.</p>
          <p>Организуем сдачу экзамена в удобных для вас регионах:</p>
          <ul>
            <li><b>Только очный формат</b> — экзамен проходит в официальных аккредитованных центрах.</li>
            <li><b>Удобная география</b> — подберём площадку в Москве, Санкт-Петербурге или другом городе РФ.</li>
          </ul>
          <p>Выдаём официальные свидетельства, которые без вопросов принимают в СРО и на тендерах.</p>
          <p>Оставьте заявку — подберём ближайший центр сдачи и рассчитаем стоимость.</p>"""),
    ('razrabotka-dokumentov', 'Разработка документов', 'assets/img/icons/pain-papers.webp', """
          <p>Разработка пакета документов по охране труда, пожарной безопасности, экологии и электробезопасности <b>под ключ</b>.</p>
          <p>Сначала найдём пробелы, потом сами всё закроем. Проводим аудит вашей текущей базы (очно или удалённо) и готовим документы строго под ваши процессы, а не копируем устаревшие шаблоны из интернета.</p>
          <p>Что входит в работу:</p>
          <ul>
            <li><b>СУОТ и охрана труда:</b> приказы, инструкции, положения, журналы.</li>
            <li><b>Смежные направления:</b> пожарная безопасность, экология, электробезопасность.</li>
            <li><b>Аудит на старте:</b> покажем, где именно могут оштрафовать, и исправим это до прихода инспектора.</li>
          </ul>
          <p>Готовим документы, которые без вопросов проходят проверки ГИТ, СРО и Ростехнадзора.</p>
          <p>Оставьте заявку — проведём аудит и пришлём точный список того, что нужно доработать.</p>"""),
]


def block(marker_from, marker_to):
    """Кусок services.html между двумя HTML-комментариями (секции переиспользуются как есть)."""
    a = SRC.index(marker_from)
    b = SRC.index(marker_to, a)
    return SRC[a:b]


EXTRA = block('<!-- ДОПОЛНИТЕЛЬНЫЕ УСЛУГИ -->', '<section id="svc-form"')
EXPERTS = block('<!-- ЭКСПЕРТЫ -->', '<!-- ВСЕ УСЛУГИ -->')
ALL = block('<!-- ВСЕ УСЛУГИ -->', '<!-- ДОПОЛНИТЕЛЬНЫЕ УСЛУГИ -->')

ABOUT_CSS = """
  /* ---------- о компании (макет Насти «Разрешительные документы / знакомство», 03.12) ---------- */
  .about-hero-grid{ display:grid; grid-template-columns:1.3fr 1fr; gap:48px; align-items:center; }
  .about-hero-grid h1{ font-size:clamp(28px,3.6vw,44px); font-weight:800; line-height:1.15; margin:0 0 18px; }
  .about-hero-grid p{ font-size:16px; color:var(--text-mid); max-width:60ch; margin:0; line-height:1.6; }
  .about-logo{ display:flex; justify-content:center; }
  .about-logo img{ width:min(320px,80%); height:auto; }
  .sdo{ display:grid; grid-template-columns:1fr 1fr; gap:36px; align-items:center; background:var(--surface); border:1px solid var(--line);
    border-radius:22px; padding:32px 40px; box-shadow:var(--shadow); }
  .sdo h2{ font-size:clamp(24px,2.8vw,32px); font-weight:800; margin:0 0 14px; }
  .sdo p{ margin:0; font-size:17px; line-height:1.6; color:var(--text-mid); }
  .sdo img{ width:100%; max-width:380px; justify-self:center; border-radius:16px; }
  /* тёмная тема: синяя половина логотипа сливалась с фоном — кладём логотип на молочную плашку */
  @media (prefers-color-scheme: dark){ .about-logo img{ background:#F7F5F0; border-radius:24px; padding:22px 28px; } }
  .doc-cards{ display:grid; grid-template-columns:repeat(3,1fr); gap:18px; }
  .doc-card{ display:flex; flex-direction:column; gap:14px; align-items:center; background:var(--surface); border:1px solid var(--line);
    border-radius:20px; padding:22px 18px; cursor:zoom-in; font:inherit; color:inherit; text-align:center;
    transition:transform .25s ease, box-shadow .25s ease; }
  .doc-card:hover{ transform:translateY(-3px); box-shadow:var(--shadow); }
  .doc-card h3{ font-size:17px; font-weight:700; margin:0; }
  .doc-card img{ width:100%; max-width:220px; aspect-ratio:3/4; object-fit:cover; object-position:top; border-radius:8px;
    border:1px solid var(--line); background:#fff; }
  .doc-card span{ font-size:13px; color:var(--text-low); }
  .other-docs{ display:flex; flex-wrap:wrap; gap:12px; margin-top:26px; }
  .other-docs span{ padding:10px 16px; border-radius:999px; background:var(--surface-raised); border:1px solid var(--line); font-size:14.5px; color:var(--text-hi); }
  .lightbox{ border:none; padding:0; background:transparent; max-width:min(92vw,900px); max-height:92vh; }
  .lightbox::backdrop{ background:rgba(10,18,30,.78); }
  .lightbox img{ display:block; max-width:100%; max-height:88vh; border-radius:10px; background:#fff; }
  .lightbox-close{ position:absolute; top:10px; right:10px; width:40px; height:40px; border-radius:50%; border:none; cursor:pointer;
    background:var(--cta); color:var(--cta-ink); font-size:22px; line-height:1; }
  @media (max-width:900px){ .about-hero-grid, .sdo{ grid-template-columns:1fr; gap:24px; } .sdo{ padding:24px 20px; } .doc-cards{ grid-template-columns:1fr; } .about-logo img{ width:200px; } }
"""

GENERIC_SCRIPT = """<script>
  // Слайдеры с точками (фото документов): листаются сами, точки переключают вручную.
  [].forEach.call(document.querySelectorAll('.slider'), function(root){
    var slides = [].slice.call(root.querySelectorAll('.slide'));
    var dots = [].slice.call(root.querySelectorAll('.dot'));
    var cur = 0, timer;
    function show(n){
      cur = (n + slides.length) % slides.length;
      slides.forEach(function(s, i){ s.classList.toggle('is-active', i === cur); });
      dots.forEach(function(d, i){ d.setAttribute('aria-current', i === cur ? 'true' : 'false'); });
    }
    function auto(){
      clearInterval(timer);
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      timer = setInterval(function(){ show(cur + 1); }, 3500);
    }
    dots.forEach(function(d, i){ d.addEventListener('click', function(){ show(i); auto(); }); });
    auto();
  });
  // Ленты-карусели (аудитории, эксперты): стрелки прокручивают на одну карточку.
  [].forEach.call(document.querySelectorAll('[data-carousel]'), function(root){
    var track = root.querySelector('[data-track]');
    function step(dir){ var card = track.firstElementChild; track.scrollBy({ left: dir * (card.offsetWidth + 16), behavior: 'smooth' }); }
    root.querySelector('.exp-prev').addEventListener('click', function(){ step(-1); });
    root.querySelector('.exp-next').addEventListener('click', function(){ step(1); });
  });
  // Документы открываются крупно по клику (правка Насти: «картинки должны открываться»).
  (function(){
    var box = document.getElementById('lightbox');
    if (!box) return;
    var img = box.querySelector('img');
    [].forEach.call(document.querySelectorAll('[data-full]'), function(b){
      b.addEventListener('click', function(){ img.src = b.dataset.full; img.alt = b.dataset.alt || ''; box.showModal(); });
    });
    box.querySelector('.lightbox-close').addEventListener('click', function(){ box.close(); });
    box.addEventListener('click', function(e){ if (e.target === box) box.close(); });
  })();
</script>"""


def shell(title, css, main):
    head, rest = SRC.split('<main>', 1)
    tail = rest[rest.index('<section id="svc-form"'):]
    tail = tail[:tail.index('<script>')] + GENERIC_SCRIPT + '\n\n</body>\n</html>\n'
    head = head.replace('<title>Услуги — Московский профессионал</title>', f'<title>{e(title)} — Московский профессионал</title>')
    head = head.replace('</style>', css + '</style>', 1)
    return head + main + tail


def carousel_ids(html_block):
    """В скопированной секции экспертов переводим id-шную карусель на общий data-carousel."""
    return (html_block.replace('<div class="experts">', '<div class="experts" data-carousel>')
            .replace('id="expertsTrack"', 'data-track'))


def text_page(slug, title, art, body):
    main = f"""<main>
  <section class="svc-hero">
    <div class="wrap">
      <a href="services.html#all" class="back-link">← Все услуги</a>
      <div class="svc-detail-grid">
        <div class="svc-detail-copy">
          <p class="eyebrow">Услуги</p>
          <h1>{e(title)}</h1>{body}
          <a href="#svc-form" class="btn btn-solid">Оставить заявку {ARROW}</a>
        </div>
        <div class="svc-detail-art"><img src="{art}" alt="" loading="eager"></div>
      </div>
    </div>
  </section>

  {EXTRA}"""
    (ROOT / f'uslugi-{slug}.html').write_text(shell(title, CSS, main), encoding='utf-8')
    return f'uslugi-{slug}.html'


def about_page():
    rooms = ''.join(f'<figure class="room"><img src="assets/img/photos/{f}.webp" alt="{e(c)}" loading="lazy"><figcaption>{e(c)}</figcaption></figure>' for f, c in ROOMS)
    docs = [
        ('assets/img/photos/license-1.webp', 'Лицензия', 'Лицензия на образовательную деятельность'),
        ('assets/img/photos/license-2.webp', 'Аккредитация по охране труда', 'Выписка из реестра аккредитованных организаций'),
        ('assets/img/docs/rekvizity.webp', 'Реквизиты', 'Карточка организации'),
    ]
    cards = ''.join(
        f'<button class="doc-card" type="button" data-full="{src}" data-alt="{e(t)}"><h3>{e(t)}</h3>'
        f'<img src="{src}" alt="{e(t)}" loading="lazy"><span>{e(sub)} · открыть</span></button>' for src, t, sub in docs)
    main = f"""<main>
  <section class="svc-hero">
    <div class="wrap">
      <a href="index.html#top" class="back-link">← На главную</a>
      <div class="about-hero-grid">
        <div>
          <p class="eyebrow">О компании</p>
          <h1>«Московский профессионал» — под каждую задачу свой ключ</h1>
          <p>Мы не стремимся быть самыми большими — наша цель заключается в том, чтобы вы получали качественные услуги и надёжное решение своих задач. Мы глубоко вникаем в ваши потребности, берём на себя организационную рутину и сопровождаем вас на каждом этапе, чтобы вы экономили время, а результат соответствовал вашим ожиданиям.</p>
        </div>
        <div class="about-logo"><img src="assets/img/logos/mp-logo-new.webp" alt="Логотип «Московский профессионал»"></div>
      </div>
    </div>
  </section>

  <section style="padding-top:24px;">
    <div class="wrap">
      <div class="section-head"><h2>Учебная аудитория</h2></div>
      <div class="rooms" data-carousel>
        <button class="exp-nav exp-prev" aria-label="Назад">{CHEV_L}</button>
        <div class="rooms-track" data-track>{rooms}</div>
        <button class="exp-nav exp-next" aria-label="Вперёд">{CHEV_R}</button>
      </div>
    </div>
  </section>

  <section style="padding-top:8px;">
    <div class="wrap">
      <div class="sdo">
        <div><h2>Своя СДО</h2><p>Обучайтесь дистанционно — а мы проконтролируем.<br>Доступ уже входит в стоимость.</p></div>
        <img src="assets/img/icons/sdo.webp" alt="Ноутбук с курсом дистанционного обучения" loading="lazy">
      </div>
    </div>
  </section>

  <section id="docs" style="padding-top:24px;">
    <div class="wrap">
      <div class="section-head"><h2>Разрешительные документы</h2></div>
      <div class="doc-cards">{cards}</div>
      <h3 class="prog-sub" style="margin-top:36px;">Другое</h3>
      <!-- TODO(Настя): файлы выписки из ЕГРЮЛ, устава, уведомления УСН и решения — тогда сделаю их открывающимися -->
      <div class="other-docs"><span>Выписка из ЕГРЮЛ</span><span>Устав</span><span>Уведомление УСН</span><span>Решение</span></div>
    </div>
  </section>

  {carousel_ids(EXPERTS)}
  {ALL}
  {EXTRA}
  <dialog class="lightbox" id="lightbox" aria-label="Документ"><button class="lightbox-close" type="button" aria-label="Закрыть">×</button><img alt=""></dialog>

  """
    (ROOT / 'o-kompanii.html').write_text(shell('О компании', CSS + ABOUT_CSS, main), encoding='utf-8')
    return 'o-kompanii.html'


if __name__ == '__main__':
    for s in SERVICES:
        print(page(*s))
    for t in TEXT_PAGES:
        print(text_page(*t))
    print(about_page())
