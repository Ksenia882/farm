import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { api, initializeCsrf } from "./api";
import "./style.css";

const sections = {
  animals: "Животноводство", crops: "Растениеводство", equipment: "Техника",
  stock: "Склад", finance: "Финансы", tasks: "Задачи",
  monitor: "Мониторинг", subsidies: "Субсидии", alerts: "Уведомления", members: "Пользователи"
};
const assetSections = ["animals", "crops", "equipment", "stock"];
const roleNames = { owner: "Владелец", manager: "Управляющий", viewer: "Наблюдатель" };
const categories = assetSections.map(key => [key, sections[key]]);
const field = (name, label, type = "text", options = null, required = false) => ({ name, label, type, options, required });
const assetFields = [
  field("name", "Название", "text", null, true), field("location", "Место / категория"),
  field("quantity", "Количество", "number", null, true), field("unit", "Единица измерения"),
  field("date", "Дата", "date"), field("notes", "Примечание", "textarea")
];
const financeFields = [
  field("name", "Название", "text", null, true),
  field("kind", "Тип операции", "select", [["income", "Доход"], ["expense", "Расход"]], true),
  field("amount", "Сумма, ₽", "number", null, true), field("date", "Дата", "date", null, true),
  field("notes", "Примечание", "textarea")
];
const taskFields = [field("name", "Название", "text", null, true),
  field("due_date", "Срок", "date", null, true), field("notes", "Примечание", "textarea")];
const sensorFields = assets => [
  field("asset", "Объект", "select", assets.map(a => [String(a.id), a.name]), true),
  field("name", "Датчик", "text", null, true), field("unit", "Единица", "text", null, true),
  field("minimum", "Минимум", "number", null, true), field("maximum", "Максимум", "number", null, true)
];
const roleFields = [field("username", "Логин существующего пользователя", "text", null, true),
  field("role", "Роль", "select", [["manager", "Управляющий"], ["viewer", "Наблюдатель"]], true)];
const emptyData = () => ({assets: [], finance: [], tasks: [], sensors: [], readings: [],
  subsidies: [], alerts: [], members: [], summary: {}});

function Header({ user, alerts, onLogout }) {
  return <header><a className="brand" href="#/">Моё хозяйство</a>{user && <nav aria-label="Навигация">
    <details><summary>Разделы</summary><div className="dropdown">
      {Object.entries(sections).filter(([key]) => key !== "members" || user.role === "owner").map(([key, title]) =>
        <a key={key} href={"#/" + key} onClick={e => { e.currentTarget.closest("details").open = false; }}>{title}</a>)}
    </div></details>
    <a href="#/alerts">Уведомления ({alerts.length})</a>
    {user.is_staff && <a href="/admin/">Админ</a>}
    <button onClick={onLogout}>Выйти</button>
  </nav>}</header>;
}

function Form({ fields, initial = {}, onSave, onCancel, title }) {
  const [values, setValues] = useState(initial);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(event) {
    event.preventDefault(); setError(""); setBusy(true);
    try {
      const result = {};
      for (const f of fields) {
        const value = values[f.name] ?? "";
        if (value !== "" || f.required) result[f.name] = value;
        else if (f.type === "date") result[f.name] = null;
        else if (f.type !== "number") result[f.name] = "";
      }
      await onSave(result);
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  return <form className="panel" onSubmit={submit}><h2>{title}</h2>
    {fields.map(f => <label key={f.name}>{f.label}
      {f.type === "select" ? <select required={f.required} value={values[f.name] ?? ""} onChange={e => setValues({...values, [f.name]: e.target.value})}>
        <option value="">Выберите</option>{f.options.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select> : f.type === "textarea" ? <textarea value={values[f.name] ?? ""} onChange={e => setValues({...values, [f.name]: e.target.value})}/> :
        <input type={f.type} step={f.type === "number" ? "any" : undefined} required={f.required}
          value={values[f.name] ?? ""} onChange={e => setValues({...values, [f.name]: e.target.value})}/>}
    </label>)}
    {error && <p className="error" role="alert">{error}</p>}
    <button disabled={busy}>Сохранить</button> {onCancel && <button type="button" className="secondary" onClick={onCancel}>Отмена</button>}
  </form>;
}

function Login({ onLogin }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(e) {
    e.preventDefault(); setBusy(true); setError("");
    const data = new FormData(e.currentTarget);
    try {
      await initializeCsrf();
      await api("session/login/", { method: "POST", body: { username: data.get("username"), password: data.get("password") } });
      await initializeCsrf();
      await onLogin();
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return <><h1>Вход в систему</h1><form className="panel" onSubmit={submit}>
    <label>Логин<input name="username" autoComplete="username" required/></label>
    <label>Пароль<input name="password" type="password" autoComplete="current-password" required/></label>
    {error && <p className="error" role="alert">{error}</p>}<button disabled={busy}>Войти</button>
  </form></>;
}

function App() {
  const [user, setUser] = useState(null);
  const [boot, setBoot] = useState(true);
  const [route, setRoute] = useState(location.hash.replace(/^#\/?/, "") || "home");
  const [data, setData] = useState(emptyData);
  const [loadedFor, setLoadedFor] = useState(null);
  const [error, setError] = useState("");
  const [form, setForm] = useState(null);
  const [search, setSearch] = useState("");
  const [revision, setRevision] = useState(0);
  const [loading, setLoading] = useState(false);
  const canWrite = user && user.role !== "viewer";

  useEffect(() => {
    const change = () => { setRoute(location.hash.replace(/^#\/?/, "") || "home"); setForm(null); setSearch(""); setError(""); };
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  useEffect(() => {
    api("me/").then(setUser).catch(() => setUser(null)).finally(() => setBoot(false));
  }, []);
  useEffect(() => {
    if (!user) return;
    let active = true;
    setLoading(true);
    const paths = ["assets/", "finance/", "tasks/", "sensors/", "readings/", "subsidies/", "alerts/"];
    const requests = paths.map(p => api(p));
    requests.push(user.role === "owner" ? api("members/") : Promise.resolve([]));
    requests.push(api("finance/summary/"));
    Promise.all(requests).then(results => {
      if (!active) return;
      const keys = ["assets", "finance", "tasks", "sensors", "readings", "subsidies", "alerts", "members", "summary"];
      setData(Object.fromEntries(keys.map((key, i) => [key, results[i] || []])));
      setLoadedFor(user.username);
      setError("");
    }).catch(e => { if (active) setError(e.message); }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [user, revision]);

  function refresh() { setRevision(r => r + 1); }
  async function logout() {
    try {
      await api("session/logout/", {method: "POST"});
      setData(emptyData()); setLoadedFor(null); setUser(null); setForm(null);
      setSearch(""); setError(""); location.hash = "/";
    }
    catch (e) { setError(e.message); }
  }
  async function save(values) {
    const payload = {...values};
    if (form.category) payload.category = form.category;
    if (form.sensor) payload.sensor = form.sensor;
    const path = form.endpoint + (form.id ? form.id + "/" : "");
    await api(path, {method: form.id ? "PATCH" : "POST", body: payload});
    setForm(null); refresh();
  }
  async function remove(endpoint, id) {
    if (!window.confirm("Удалить запись?")) return;
    try { await api(endpoint + id + "/", {method: "DELETE"}); refresh(); }
    catch (e) { setError(e.message); }
  }
  async function complete(id) {
    try { await api("tasks/" + id + "/complete/", {method: "POST"}); refresh(); }
    catch (e) { setError(e.message); }
  }
  function openForm(endpoint, fields, initial = {}, extra = {}) {
    setForm({endpoint, fields, initial, ...extra}); window.scrollTo(0, 0);
  }
  function actions(endpoint, fields, row) {
    return canWrite && <span className="actions">
      <button className="link" onClick={() => openForm(endpoint, fields, row, {id: row.id})}>Изменить</button>
      <button className="link" onClick={() => remove(endpoint, row.id)}>Удалить</button>
    </span>;
  }
  function addButton(endpoint, fields, initial = {}, extra = {}, label = "+ Добавить запись") {
    return canWrite && <button onClick={() => openForm(endpoint, fields, initial, extra)}>{label}</button>;
  }
  const counts = Object.fromEntries(assetSections.map(k => [k, data.assets.filter(a => a.category === k).length]));
  counts.finance = data.finance.length; counts.tasks = data.tasks.length;
  let content = null;
  if (boot) content = <p>Загрузка…</p>;
  else if (!user) content = <Login onLogin={async () => {
    const nextUser = await api("me/");
    setData(emptyData()); setLoadedFor(null); setUser(nextUser); location.hash = "/";
  }}/>;
  else if (loadedFor !== user.username) content = error
    ? <button onClick={refresh}>Повторить загрузку</button>
    : <p>Загрузка данных хозяйства…</p>;
  else if (form) content = <Form key={form.endpoint + (form.id || "new")} title={(form.id ? "Изменить запись" : "Новая запись") + (form.category ? " · " + sections[form.category] : "")}
    fields={form.fields} initial={form.initial} onSave={save} onCancel={() => setForm(null)}/>;
  else if (route === "home") content = <>
    <h1>Обзор хозяйства</h1><p>Управление ресурсами и процессами предприятия</p>
    <div className="grid">{Object.entries(sections).filter(([k]) => !["alerts", "members"].includes(k)).map(([key, title]) =>
      <a className="card" href={"#/" + key} key={key}><h2>{title}</h2>
        {key in counts ? <><strong>{counts[key]}</strong><p>Записей</p></> :
          key === "monitor" ? <>Датчиков: {data.sensors.length}</> : <>Подходящие направления</>}
      </a>)}</div>
    <h2>Уведомления</h2>{data.alerts.length ? data.alerts.map(a => <div className="card" key={a.type + a.id}>{a.message}</div>) : <p>Нет активных уведомлений.</p>}
  </>;
  else if (assetSections.includes(route)) {
    const rows = data.assets.filter(a => a.category === route && a.name.toLowerCase().includes(search.toLowerCase()));
    content = <><h1>{sections[route]}</h1>{addButton("assets/", assetFields, {quantity: "0"}, {category: route})}
      <label className="search">Поиск по названию<input value={search} onChange={e => setSearch(e.target.value)}/></label>
      <div className="scroll"><table><thead><tr>{["Название", "Место / категория", "Количество", "Дата", "Примечание", "Действия"].map(t => <th key={t}>{t}</th>)}</tr></thead>
        <tbody>{rows.map(r => <tr key={r.id}><td>{r.name}</td><td>{r.location || "—"}</td><td>{r.quantity} {r.unit}</td><td>{r.date || "—"}</td><td>{r.notes || "—"}</td>
          <td>{actions("assets/", assetFields, r)}{canWrite && <button className="link" onClick={() => openForm("sensors/", sensorFields(data.assets), {asset: String(r.id)})}>Датчик</button>}</td></tr>)}
          {!rows.length && <tr><td colSpan="6">Записей нет.</td></tr>}</tbody></table></div></>;
  } else if (route === "finance") {
    const summary = data.summary || {};
    content = <><h1>Финансы</h1>{addButton("finance/", financeFields)}
      <p>Доходы: {summary.income ?? "0"} ₽ · Расходы: {summary.expense ?? "0"} ₽ · Баланс: {summary.balance ?? "0"} ₽</p>
      <div className="scroll"><table><thead><tr><th>Название</th><th>Тип</th><th>Сумма</th><th>Дата</th><th>Действия</th></tr></thead><tbody>
        {data.finance.map(r => <tr key={r.id}><td>{r.name}</td><td>{r.kind === "income" ? "Доход" : "Расход"}</td><td>{r.amount} ₽</td><td>{r.date}</td><td>{actions("finance/", financeFields, r)}</td></tr>)}
      </tbody></table></div></>;
  } else if (route === "tasks") {
    content = <><h1>Задачи</h1>{addButton("tasks/", taskFields)}
      {data.tasks.map(r => <div className="card" key={r.id}><h2>{r.name}</h2><p>{r.due_date} · {r.status === "done" ? "Выполнена" : "Открыта"}</p><p>{r.notes}</p>
        {actions("tasks/", taskFields, r)} {canWrite && r.status === "open" && <button onClick={() => complete(r.id)}>Отметить выполненной</button>}</div>)}
      {!data.tasks.length && <p>Задач пока нет.</p>}</>;
  } else if (route === "monitor") {
    const fields = sensorFields(data.assets);
    content = <><h1>Мониторинг</h1><p>Учебный режим. Показания вводятся вручную.</p>
      {addButton("sensors/", fields, {}, {}, "+ Добавить датчик")}
      <div className="grid">{data.sensors.map(s => <div className="card" key={s.id}><h2>{s.name}</h2><p>{s.asset_name} · Норма {s.minimum}–{s.maximum} {s.unit}</p>
        {actions("sensors/", fields, s)} {canWrite && <button onClick={() => openForm("readings/", [field("value", "Показание", "number", null, true)], {}, {sensor: s.id})}>Ввести показание</button>}</div>)}</div>
      <h2>История измерений</h2><div className="scroll"><table><thead><tr><th>Датчик</th><th>Значение</th><th>Время</th><th>Состояние</th></tr></thead><tbody>
      {data.readings.map(r => <tr key={r.id}><td>{r.sensor_name}</td><td>{r.value} {r.unit}</td><td>{new Date(r.created).toLocaleString("ru-RU")}</td><td>{r.in_range ? "Норма" : "Вне нормы"}</td></tr>)}</tbody></table></div></>;
  } else if (route === "subsidies") {
    content = <><h1>Субсидии</h1><p>Подбор по направлениям хозяйства. Условия нужно проверить по источнику.</p>
      {data.subsidies.map(s => <div className="card" key={s.id}><h2>{s.name}</h2><p>{s.description}</p><p>Срок: {s.deadline || "Уточняется"}</p>
        {s.source && <a href={s.source} rel="noreferrer">Источник</a>}</div>)}
      {!data.subsidies.length && <p>Подходящих записей пока нет.</p>}</>;
  } else if (route === "alerts") {
    content = <><h1>Уведомления</h1>{data.alerts.map(a => <div className="card" key={a.type + a.id}>{a.message}</div>)}
      {!data.alerts.length && <p>Нет активных уведомлений.</p>}</>;
  } else if (route === "members" && user.role === "owner") {
    content = <><h1>Пользователи</h1>{addButton("members/", roleFields, {}, {}, "+ Добавить пользователя")}
      {data.members.map(r => <div className="card" key={r.id}>{r.member_name} · {roleNames[r.role]}
        <button className="link" onClick={() => openForm("members/", [roleFields[1]], {role: r.role}, {id: r.id})}>Изменить роль</button>
        <button className="link" onClick={() => remove("members/", r.id)}>Удалить доступ</button></div>)}</>;
  } else content = <p>Раздел недоступен. <a href="#/">На главную</a></p>;

  return <><Header user={user} alerts={data.alerts} onLogout={logout}/><main>
    {error && <p className="error" role="alert">{error}</p>}{loading && user && <p className="muted">Обновление данных…</p>}{content}
  </main></>;
}

createRoot(document.getElementById("root")).render(<App/>);
