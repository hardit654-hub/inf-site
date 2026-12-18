function customHTML(v,d){
  return `
  <article class="card task" style="border-left:5px solid var(--accent)"><p style="margin:0"><b>Вариант 5 — на исправление оценки.</b> Решите все четыре задания. В ответ записывается целое число.</p></article>

  <article class="card task">
    <div class="task-head"><span class="num">Задание 1</span><h2>Граф и таблица расстояний</h2></div>
    <p>На рисунке справа схема дорог <i>N</i>-ского района изображена в виде графа, в таблице содержатся сведения о длинах этих дорог (в километрах).</p>
    <div class="figure" style="display:block;text-align:center"><img src="${d.img1}" alt="Таблица расстояний и схема дорог" style="max-width:100%;height:auto"></div>
    <p>Так как таблицу и схему рисовали независимо друг от друга, нумерация населённых пунктов в таблице никак не связана с буквенными обозначениями на графе. ${d.t1}</p>
    <p>В ответе запишите целое число – так, как оно указано в таблице.</p>
    ${answerRow(v,1)}
  </article>

  <article class="card task">
    <div class="task-head"><span class="num">Задание 4</span><h2>Условие Фано</h2></div>
    <p>${d.t4}</p>
    <p style="font-size:14px;color:var(--muted)"><i>Примечание.</i> Условие Фано означает, что никакое кодовое слово не является началом другого кодового слова. Это обеспечивает возможность однозначной расшифровки закодированных сообщений.</p>
    ${answerRow(v,4)}
  </article>

  <article class="card task">
    <div class="task-head"><span class="num">Задание 11</span><h2>Информационный объём</h2></div>
    <p>${d.t11}</p>
    <p><b>Решите это задание двумя способами:</b> вручную (на черновике) и с помощью программы на Python. В поле «Ответ» впишите число, в поле «Программа» — текст вашей программы. Запустить её можно прямо здесь, кнопкой «Запустить».</p>
    ${answerRow(v,11)}
    ${solveBlock(v)}
  </article>

  <article class="card task">
    <div class="task-head"><span class="num">Задание 12</span><h2>Исполнитель МТ</h2></div>
    ${MT_RULES}
    <p>На ленте в соседних ячейках записана последовательность из 1000 символов, включающая только нули и единицы. Ячейки справа и слева от последовательности заполнены пустыми символами «λ». В начальный момент времени головка расположена в ближайшей ячейке справа от последовательности.</p>
    <p>Программа работы исполнителя:</p>
    <div class="scroll"><table class="t prog">
    <tr><th class="corner"></th><th>λ</th><th>1</th><th>0</th></tr>
    <tr><th>q<sub>0</sub></th><td>λ, L, q<sub>1</sub></td><td></td><td></td></tr>
    <tr><th>q<sub>1</sub></th><td>λ, S, q<sub>1</sub></td><td>0, S, q<sub>1</sub></td><td>1, L, q<sub>1</sub></td></tr>
    </table></div>
    <p>После выполнения программы на ленте осталось ровно 343 нуля. Определите максимально возможное число нулей в исходной последовательности.</p>
    ${answerRow(v,12)}
  </article>`;
}
function tasksHTML(v){
  const d=V[v];
  if(d.custom)return customHTML(v,d);
