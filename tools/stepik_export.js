/* Выгрузка структуры курса Степика в JSON.

   1. Открыть https://stepik.org в браузере и войти в аккаунт с доступом к курсу.
   2. Открыть любой урок этого курса (чтобы вкладка была на домене stepik.org).
   3. F12 → вкладка Console → вставить весь этот текст → Enter.
   4. Браузер скачает steps_all_125485.json — положить в папку sources/ репозитория.

   Скрипт только читает API под твоей сессией, ничего не меняет.
   Если какой-то раздел не загрузится — он пропустит его, продолжит и напишет об этом. */
(async () => {
  const COURSE = 125485;
  const BATCH = 20;
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const get = async url => {
    const r = await fetch(url, { credentials: 'include' });
    if (!r.ok) throw new Error(url + ' → HTTP ' + r.status);
    return r.json();
  };

  const out = { meta: { course: COURSE, saved: new Date().toISOString() }, sections: {}, lessons: {}, steps: {} };
  const errors = [];
  let done = 0;

  const course = (await get(`/api/courses/${COURSE}`)).courses[0];
  out.meta.title = course.title;
  console.log(`Курс «${course.title}», разделов: ${course.sections.length}. Поехали…`);

  for (const secId of course.sections) {
    try {
      const sec = (await get(`/api/sections/${secId}`)).sections[0];
      out.sections[secId] = { title: sec.title, units: sec.units };
      for (const uid of sec.units) {
        const unit = (await get(`/api/units/${uid}`)).units[0];
        const lesson = (await get(`/api/lessons/${unit.lesson}`)).lessons[0];
        out.lessons[lesson.id] = { title: lesson.title, steps: lesson.steps };
        if (!lesson.steps.length) { errors.push(`пустой урок: ${lesson.title} (${lesson.id})`); continue; }
        for (let i = 0; i < lesson.steps.length; i += BATCH) {
          const ids = lesson.steps.slice(i, i + BATCH);
          const data = await get('/api/steps?' + ids.map(id => 'ids[]=' + id).join('&'));
          for (const st of data.steps) {
            out.steps[st.id] = {
              lesson: st.lesson,
              position: st.position,
              name: st.block ? st.block.name : '',
              text: st.block ? st.block.text : '',
              options: st.block && st.block.options ? st.block.options : null
            };
          }
          await sleep(120);
        }
        done++;
        if (done % 10 === 0) console.log(`  …${done} уроков, ${Object.keys(out.steps).length} шагов`);
      }
    } catch (e) {
      errors.push(`${secId}: ${e.message}`);
      console.warn('пропущен раздел', secId, e.message);
    }
  }

  out.meta.errors = errors;
  const blob = new Blob([JSON.stringify(out)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'steps_all_' + COURSE + '.json';
  a.click();
  console.log(`Готово: ${Object.keys(out.steps).length} шагов, ${Object.keys(out.lessons).length} уроков, ошибок: ${errors.length}`);
  if (errors.length) console.log('Проблемы:', errors);
})();
