export const statuses = ["pendiente", "en progreso", "completada"];

function validTask(task) {
  return typeof task?.id === "string" &&
    /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(task.id) &&
    typeof task.title === "string" && typeof task.description === "string" &&
    ["baja", "media", "alta"].includes(task.priority) && statuses.includes(task.status);
}

function connectionError(error) {
  return new Error(error.name === "TimeoutError"
    ? "Se agotó el tiempo de espera del servidor."
    : "No se pudo conectar con el servidor.");
}

async function request(method, id, body) {
  const path = id ? "/api/tasks/" + encodeURIComponent(id) : "/api/tasks";
  const options = { method, signal: AbortSignal.timeout(15000), redirect: "error" };
  if (body) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(body);
  }

  let response;
  try {
    response = await fetch(path, options);
  } catch (error) {
    throw connectionError(error);
  }

  const code = response.status;
  if (!response.ok) {
    const messages = {
      400: "No se pudo procesar la solicitud.",
      404: "La tarea ya no existe.",
      422: "Revisa los datos introducidos."
    };
    const message = code >= 500 ? "El servidor no pudo completar la operación." : messages[code];
    const error = new Error(message || "La solicitud fue rechazada.");
    error.status = code;
    throw error;
  }

  if (method === "DELETE" && code === 204) return;
  const unexpected = new Error("El servidor devolvió una respuesta inesperada.");
  if (code !== (method === "POST" ? 201 : 200) || method === "DELETE") throw unexpected;
  let data;
  try {
    data = await response.json();
  } catch (error) {
    if (error instanceof SyntaxError) throw unexpected;
    throw connectionError(options.signal.reason || error);
  }
  if (method === "GET") {
    if (!Array.isArray(data) || !data.every(validTask)) throw unexpected;
  } else if (!validTask(data) || (id && data.id !== id)) {
    throw unexpected;
  }
  return data;
}

export const listTasks = () => request("GET");
export const createTask = data => request("POST", null, data);
export const updateStatus = (id, status) => request("PATCH", id, { status });
export const deleteTask = id => request("DELETE", id);
