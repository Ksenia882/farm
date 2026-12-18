let csrfToken = "";

export async function initializeCsrf() {
  const response = await fetch("/api/session/csrf/", { credentials: "same-origin" });
  if (!response.ok) throw new Error("Не удалось получить защитный токен.");
  csrfToken = (await response.json()).csrfToken;
}

export async function api(path, options = {}) {
  const method = options.method || "GET";
  if (!["GET", "HEAD", "OPTIONS"].includes(method) && !csrfToken) await initializeCsrf();
  const response = await fetch("/api/" + path, {
    ...options, method, credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      ...(csrfToken ? { "X-CSRFToken": csrfToken } : {}),
      ...options.headers
    },
    body: options.body === undefined ? undefined : JSON.stringify(options.body)
  });
  const data = response.status === 204 ? null : await response.json().catch(() => null);
  if (!response.ok) {
    const details = data && typeof data === "object"
      ? Object.entries(data).map(([key, value]) => key === "detail" ? value : key + ": " + [].concat(value).join(", ")).join("; ")
      : "";
    const error = new Error(details || "Ошибка запроса (" + response.status + ").");
    error.status = response.status;
    throw error;
  }
  return data;
}
