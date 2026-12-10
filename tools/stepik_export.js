/* Выгрузка структуры курса Степика в JSON — для привязки заданий сайта к шагам.

   Как пользоваться:
   1. Открыть https://stepik.org в браузере и войти в аккаунт, у которого есть доступ к курсу.
   2. Открыть любой урок этого курса (чтобы страница была на домене stepik.org).
   3. Открыть консоль разработчика (F12 → Console), вставить весь этот файл, нажать Enter.
   4. Через несколько минут браузер скачает файл steps_all_<id>.json — положить его в sources/.

   Скрипт ничего не меняет на Степике, только читает API под вашей сессией.
   Шаги запрашиваются пачками по 20, чтобы не упереться в ограничение частоты. */
(async () => {
  const COURSE = 125485;                 // курс «ЕГЭ Информатика №1-27»
  const BATCH = 20;                      // сколько шагов тянуть за один запрос
  const pause = ms => new Promise(r => setTimeout(r, ms));
  const get = async url => {
    const r = await fetch(url, { credentials: 'include' });
    if (!r.ok) throw new Error(url + ' → HTTP ' + r.status);
    return r.json();
  };

  console.log('Старт выгрузки курса', COURSE);
  const course = (await get(`/api/courses/${COURSE}`)).courses[0];
  const out = {
    meta: { course: COURSE, title: course.title, sections: course.sections.length },
    sections: {}, lessons: {}, steps: {}
  };

  for (const secId of course.sections) {
    const sec = (await get(`/api/sections/${secId}`)).sections[0];
    out.sections[secId] = { title: sec.title, units: sec.units };
    for (const uid of sec.units) {
      const unit = (await get(`/api/units/${uid}`)).units[0];
      const lesson = (await get(`/api/lessons/${unit.lesson}`)).lessons[0];
      out.lessons[lesson.id] = { title: lesson.title, steps: lesson.steps };
      for (let i = 0; i < lesson.steps.length; i += BATCH) {
        const ids = lesson.steps.slice(i, i + BATCH);
        const url = '/api/steps?' + ids.map(id => 'ids[]=' + id).join('&');
        const data = await get(url);
        for (const st of data.steps) {
          out.steps[st.id] = {
            lesson: st.lesson, position: st.position,
            name: st.block ? st.block.name : '',
            text: st.block ? st.block.text : ''
          };
        }
        await pause(120);
      }
      console.log(`  ${sec.title} → ${lesson.title}: ${lesson.steps.length} шагов`);
    }
  }

  const blob = new Blob([JSON.stringify(out)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'steps_all_' + COURSE + '.json';
  a.click();
  console.log('Готово:', Object.keys(out.steps).length, 'шагов. Файл скачан.');
})();
