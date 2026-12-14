import { createTask, deleteTask, listTasks, statuses, updateStatus } from "./api.js";

const form = document.querySelector("form");
const title = document.querySelector("#title");
const titleError = document.querySelector("#title-error");
const submit = form.querySelector("button");
const list = document.querySelector("#tasks");
const empty = document.querySelector("#empty");
const count = document.querySelector("#count");
const notice = document.querySelector("[role=status]");
const alertBox = document.querySelector("[role=alert]");
const retry = document.querySelector("#retry");
const warning = document.querySelector("#creation-warning");
const uncertainCreations = new Set();
let busy = false;
let needsRefresh = true;

function element(tag, text = "", className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

function capitalize(value) {
  return value[0].toUpperCase() + value.slice(1);
}

function controls() {
  retry.hidden = !needsRefresh || busy;
  for (const control of document.querySelectorAll("form button, .actions > *")) {
    control.disabled = busy || needsRefresh;
  }
}

function updateCount() {
  count.textContent = "(" + list.childElementCount + ")";
  empty.hidden = list.childElementCount !== 0;
}

function clearFeedback() {
  notice.textContent = "";
  alertBox.textContent = "";
  list.querySelector(".action-error")?.remove();
}

function reportError(message, card) {
  alertBox.textContent = message;
  if (card) {
    const local = element("p", message, "action-error");
    local.setAttribute("aria-hidden", "true");
    card.querySelector(".actions").append(local);
  }
}

// Serializar consultas y escrituras evita que una respuesta anterior reemplace datos nuevos.
async function run(progress, action, focusTarget, { reading = false, card, creation } = {}) {
  if (busy || (needsRefresh && !reading)) return;
  busy = true;
  controls();
  clearFeedback();
  notice.textContent = progress;
  const indicator = element("p", progress);
  indicator.setAttribute("aria-hidden", "true");
  card?.append(indicator);
  let reconcile = false;
  try {
    const result = await action();
    updateCount();
    notice.textContent = result;
    needsRefresh = false;
  } catch (error) {
    notice.textContent = "";
    if (reading) {
      needsRefresh = true;
      reportError(error.message + " Vuelve a intentarlo.");
    } else if (error.status === 404) {
      reconcile = true;
      needsRefresh = true;
    } else if (!error.status || error.status >= 500) {
      needsRefresh = true;
      if (creation) {
        uncertainCreations.add(creation);
        updateWarning();
      }
      reportError(error.message + " No se pudo confirmar el cambio. Actualiza el listado antes de repetirlo.");
    } else {
      reportError(error.message, card);
    }
  } finally {
    indicator.remove();
    busy = false;
    controls();
  }
  if (reconcile) {
    await load("La tarea ya no existe. ");
  } else if (needsRefresh) {
    retry.focus();
    retry.scrollIntoView({ block: "center" });
  } else if (focusTarget) {
    const target = focusTarget();
    if (document.activeElement === document.body) target.focus();
    if (document.activeElement === target) {
      const region = target.closest(".actions") || target;
      region.scrollIntoView({ block: "nearest" });
    }
  }
}

function load(prefix = "") {
  const recovering = Boolean(prefix) || !retry.hidden;
  return run(prefix + "Cargando tareas…", async () => {
    const tasks = await listTasks();
    list.replaceChildren(...tasks.map(taskCard));
    return recovering ? prefix + "Listado actualizado." : "";
  }, recovering ? () => title : null, { reading: true });
}

function taskCard(task) {
  const card = element("article");
  const summary = element("div", "", "summary");
  summary.append(element("h3", task.title), element("span", capitalize(task.priority), task.priority));
  card.append(summary);
  if (task.description) card.append(element("p", task.description));

  const actions = element("div", "", "actions");
  const select = element("select");
  select.setAttribute("aria-label", "Estado de " + task.title);
  for (const status of statuses) {
    select.add(new Option(capitalize(status), status));
  }
  select.value = task.status;
  select.dataset.state = task.status;
  const remove = element("button", "Eliminar", "remove");
  remove.setAttribute("aria-label", "Eliminar " + task.title);
  actions.append(select, remove);
  card.append(actions);

  select.addEventListener("change", () => {
    const requested = select.value;
    select.value = task.status;
    run("Actualizando estado…", async () => {
      task = await updateStatus(task.id, requested);
      select.value = task.status;
      select.dataset.state = task.status;
      return "Estado actualizado.";
    }, () => select, { card });
  });

  remove.addEventListener("click", () => {
    if (!confirm("¿Quieres eliminar la tarea «" + task.title + "»? Esta acción no se puede deshacer.")) return;
    const neighbor = card.nextElementSibling || card.previousElementSibling;
    run("Eliminando tarea…", async () => {
      await deleteTask(task.id);
      card.remove();
      return "Tarea eliminada.";
    }, () => card.isConnected ? remove : neighbor?.querySelector("select") || title, { card });
  });
  return card;
}

function creationData() {
  const { description, priority } = form.elements;
  return { title: title.value.trim(), description: description.value, priority: priority.value };
}

function updateWarning() {
  warning.textContent = uncertainCreations.has(JSON.stringify(creationData()))
    ? "No se pudo confirmar la creación anterior. Revisa el listado. Si vuelves a enviar estos datos, podrías duplicar la tarea."
    : "";
}

form.addEventListener("input", updateWarning);
title.addEventListener("input", () => {
  title.removeAttribute("aria-invalid");
  titleError.textContent = "";
});

form.addEventListener("submit", event => {
  event.preventDefault();
  if (busy || needsRefresh) return;
  clearFeedback();
  if (!title.value.trim()) {
    title.setAttribute("aria-invalid", "true");
    titleError.textContent = "Escribe un título para la tarea.";
    title.focus();
    return;
  }
  const data = creationData();
  const creation = JSON.stringify(data);
  if (uncertainCreations.has(creation) &&
      !confirm("La creación anterior pudo completarse. ¿Quieres enviar los mismos datos y crear otra tarea?")) {
    return;
  }
  run("Creando tarea…", async () => {
    const fields = Array.from(form.elements);
    fields.forEach(field => field.disabled = true);
    submit.textContent = "Creando…";
    try {
      const task = await createTask(data);
      list.append(taskCard(task));
      uncertainCreations.delete(creation);
      form.reset();
      updateWarning();
      return "Tarea creada.";
    } finally {
      fields.forEach(field => field.disabled = false);
      submit.textContent = "＋ Crear tarea";
    }
  }, () => title, { creation });
});

retry.addEventListener("click", () => load());
load();
