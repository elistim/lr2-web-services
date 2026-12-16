const $ = s => document.querySelector(s);
const keys = ['id', 'name', 'category', 'price', 'minutes', 'discount'];
const labels = {id:'Номер услуги', price:'Цена, ₽', minutes:'Время, мин', discount:'Скидка, %'};
const fmt = v => v == null ? '–' : v.toLocaleString('ru-RU');
const dialog = $('dialog'), form = $('#edit');
let sort = 'id', order = 'asc', current, deleting, version = 0;

async function request(path, method='GET', data) {
  const r = await fetch('/api/' + path, {method, headers:{'Content-Type':'application/json'},
    body: JSON.stringify(data), cache:'no-store'});
  if (r.status === 204) return;
  const result = await r.json();
  if (!r.ok) throw new Error(result.message || 'Проверьте данные');
  return result;
}

function edit(item={}, remove=false) {
  current = item.id;
  deleting = remove;
  $('h2').textContent = remove ? 'Удалить услугу?' : current ? 'Изменить услугу' : 'Новая услуга';
  $('#inputs').hidden = remove;
  $('#submit').classList.toggle('danger', remove);
  $('#submit').textContent = remove ? 'Удалить' : 'Сохранить';
  $('#question').textContent = remove ? item.name : '';
  $('#error').textContent = '';
  for (const k of keys.slice(1)) form.elements[k].value = item[k] ?? (k==='discount' ? 0 : '');
  dialog.showModal();
}

function action(cell, item, remove) {
  const b = document.createElement('button');
  b.title = (remove ? 'Удалить' : 'Изменить') + ' · ' + item.name;
  b.setAttribute('aria-label', b.title);
  const d = remove ? 'M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7M14 10v7'
                   : 'M4 16 16 4q2-2 4 0t0 4L8 20l-5 1zM14 6l4 4';
  b.innerHTML = '<svg viewBox="0 0 24 24"><path d="'+d+'"/></svg>';
  b.onclick = () => edit(item,remove);
  cell.append(b);
}

async function show(stats=false, msg='') {
  const id = ++version;
  $('#message').textContent = '';
  try {
    const rows = await request(stats ? 'stats' : 'services?sort='+sort+'&order='+order);
    if (id !== version) return;
    $('#stats').hidden = !stats;
    $('#catalog').hidden = stats;
    $('#metrics').setAttribute('aria-pressed', stats);
    $('#menu').setAttribute('aria-pressed', !stats);
    const body = $(stats ? '#stats tbody' : '#list tbody');
    body.replaceChildren();
    if (stats) {
      for (const [k,label] of Object.entries(labels)) {
        const r = body.insertRow();
        r.insertCell().textContent = label;
        for (const f of ['min','avg','max']) r.insertCell().textContent = fmt(rows[k][f]);
      }
    } else {
      $('#empty').hidden = rows.length > 0;
      $('#total').textContent = rows.length;
      document.querySelectorAll('th button').forEach((b,i)=>{
        b.querySelector('span').textContent = keys[i] !== sort ? '' : order === 'asc' ? '↑' : '↓';
      });
      for (const item of rows) {
        const r = body.insertRow();
        for (const k of keys) r.insertCell().textContent = fmt(item[k]);
        const cell = r.insertCell();
        action(cell,item,false);
        action(cell,item,true);
      }
    }
    $('#message').textContent = msg;
  } catch(e) { $('#message').textContent = 'Ошибка загрузки. ' + e.message; }
}

form.onsubmit = async event => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  for (const k of keys.slice(3)) data[k] = Number(data[k]);
  $('#submit').disabled = true;
  try {
    await request('services'+(current ? '/'+current : ''), deleting ? 'DELETE' : current ? 'PUT' : 'POST',
                  deleting ? undefined : data);
    dialog.close();
    await show(false, deleting ? 'Услуга удалена' : current ? 'Изменения сохранены' : 'Услуга добавлена');
  } catch(e) { $('#error').textContent = e.message; }
  finally { $('#submit').disabled = false; }
};
$('#add').onclick = () => edit();
$('#cancel').onclick = $('#close').onclick = () => dialog.close();
$('#metrics').onclick = () => show(true);
$('#menu').onclick = () => show();
document.querySelectorAll('th button').forEach((b,i)=>b.onclick=()=>{
  order = sort === keys[i] && order === 'asc' ? 'desc' : 'asc';
  sort = keys[i];
  show();
});
show();
