/** Ticketak APIa probatzeko interfazea. Markarik gabe: fetch soila. */

const STATUSES = ["open", "in_progress", "blocked", "closed"];
const LOG_LIMIT = 8;

/**
 * APIaren oinarria. UIa `/ui/` bidean zerbitzatzen denean katea hutsa da eta
 * eskaerak jatorri berdinera joaten dira. Proxy batek aurrizkia eransten
 * badio (`/api/ui/`), aurrizki hori errespetatzen da; `?api=...` parametroak
 * eskuz gainidazten du.
 */
const API_BASE = resolveApiBase();

function resolveApiBase() {
  const override = new URLSearchParams(window.location.search).get("api");
  if (override) {
    return override.replace(/\/+$/, "");
  }
  const path = window.location.pathname.replace(/\/ui(?:\/index\.html)?\/?$/, "");
  return path === window.location.pathname ? "" : path;
}

function apiUrl(path) {
  return `${API_BASE}${path}`;
}

const els = {
  createForm: document.getElementById("create-form"),
  filterForm: document.getElementById("filter-form"),
  table: document.getElementById("tickets-table"),
  tbody: document.getElementById("tickets-body"),
  empty: document.getElementById("empty"),
  count: document.getElementById("count"),
  message: document.getElementById("message"),
  warning: document.getElementById("api-warning"),
  log: document.getElementById("log"),
  refresh: document.getElementById("refresh"),
  clearLog: document.getElementById("clear-log"),
};

const logEntries = [];
let messageTimer = null;

/* ---------------------------------------------------------------- Oharrak */

function showMessage(text, kind = "ok") {
  els.message.textContent = text;
  els.message.className = `message ${kind}`;
  els.message.hidden = false;
  window.clearTimeout(messageTimer);
  messageTimer = window.setTimeout(() => {
    els.message.hidden = true;
  }, 6000);
}

function logCall(method, url, statusCode, payload) {
  logEntries.unshift({
    time: new Date().toLocaleTimeString("eu-ES", { hour12: false }),
    method,
    url,
    statusCode,
    payload,
  });
  logEntries.length = Math.min(logEntries.length, LOG_LIMIT);
  els.log.textContent = logEntries.map(formatLogEntry).join("\n\n");
}

function formatLogEntry(entry) {
  const body =
    entry.payload === null || entry.payload === undefined
      ? "(gorputzik gabe)"
      : JSON.stringify(entry.payload, null, 2);
  return `[${entry.time}] ${entry.method} ${entry.url} -> ${entry.statusCode}\n${body}`;
}

function describeError(payload, statusCode) {
  const detail = payload && payload.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        const field = Array.isArray(item.loc) ? item.loc.slice(1).join(".") : "";
        return field ? `${field}: ${item.msg}` : item.msg;
      })
      .join(" · ");
  }
  if (statusCode === 405) {
    return (
      "HTTP 405: metodoa ez da onartzen. Ziurrenik UIa ez dabil FastAPI-ren " +
      "helbide berean — ireki http://127.0.0.1:8000/ui/"
    );
  }
  return `HTTP ${statusCode}`;
}

function formatDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleString("eu-ES", { dateStyle: "short", timeStyle: "short" });
}

/* ------------------------------------------------------------------- APIa */

async function api(path, { method = "GET", body } = {}) {
  const url = apiUrl(path);
  const options = { method, headers: { Accept: "application/json" } };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }

  let response;
  try {
    response = await fetch(url, options);
  } catch (error) {
    logCall(method, url, "sarea", String(error));
    throw new Error("Ezin izan da APIarekin konektatu");
  }

  const text = await response.text();
  let payload = null;
  if (text) {
    try {
      payload = JSON.parse(text);
    } catch {
      payload = text;
    }
  }

  logCall(method, url, response.status, payload);

  if (!response.ok) {
    throw new Error(describeError(payload, response.status));
  }
  return payload;
}

/* --------------------------------------------------------------- Iragazkiak */

function currentFilters() {
  const data = new FormData(els.filterForm);
  return {
    q: String(data.get("q") ?? ""),
    status: String(data.get("status") ?? ""),
    priority: String(data.get("priority") ?? ""),
  };
}

function buildTicketsUrl({ q, status, priority }) {
  const params = new URLSearchParams();
  // `q` beti bidaltzen da (hutsa ere bai): horrela `q=""` kasua probatzen da.
  params.set("q", q);
  if (status) {
    params.set("status", status);
  }
  if (priority) {
    params.set("priority", priority);
  }
  return `/tickets?${params.toString()}`;
}

/* ------------------------------------------------------------------- Zerrenda */

async function loadTickets() {
  const url = buildTicketsUrl(currentFilters());
  try {
    const tickets = await api(url);
    renderTickets(tickets);
  } catch (error) {
    showMessage(error.message, "error");
  }
}

function renderTickets(tickets) {
  els.tbody.replaceChildren();
  els.count.textContent = `${tickets.length} ticket`;
  els.table.hidden = tickets.length === 0;
  els.empty.hidden = tickets.length > 0;

  for (const ticket of tickets) {
    els.tbody.append(buildRow(ticket));
  }
}

function buildRow(ticket) {
  const row = document.createElement("tr");

  row.append(cell(String(ticket.id), "num"));

  const titleCell = document.createElement("td");
  const title = document.createElement("strong");
  title.textContent = ticket.title;
  titleCell.append(title);
  if (ticket.description) {
    const description = document.createElement("p");
    description.className = "desc";
    description.textContent = ticket.description;
    titleCell.append(description);
  }
  row.append(titleCell);

  const statusCell = document.createElement("td");
  const select = document.createElement("select");
  select.dataset.current = ticket.status;
  select.setAttribute("aria-label", `#${ticket.id} ticketaren egoera`);
  for (const status of STATUSES) {
    const option = document.createElement("option");
    option.value = status;
    option.textContent = status;
    option.selected = status === ticket.status;
    select.append(option);
  }
  select.addEventListener("change", () => changeStatus(ticket, select));
  statusCell.append(select);
  row.append(statusCell);

  const priorityCell = document.createElement("td");
  const badge = document.createElement("span");
  badge.className = `badge priority-${ticket.priority}`;
  badge.textContent = ticket.priority;
  priorityCell.append(badge);
  row.append(priorityCell);

  row.append(cell(ticket.assignee ?? "—"));
  row.append(cell(formatDate(ticket.created_at), "muted"));

  const actionsCell = document.createElement("td");
  const deleteButton = document.createElement("button");
  deleteButton.type = "button";
  deleteButton.className = "danger ghost small";
  deleteButton.textContent = "Ezabatu";
  deleteButton.addEventListener("click", () => removeTicket(ticket));
  actionsCell.append(deleteButton);
  row.append(actionsCell);

  return row;
}

function cell(text, className = "") {
  const td = document.createElement("td");
  td.textContent = text;
  if (className) {
    td.className = className;
  }
  return td;
}

/* ------------------------------------------------------------------- Ekintzak */

async function changeStatus(ticket, select) {
  const previous = select.dataset.current;
  const next = select.value;
  if (next === previous) {
    return;
  }

  select.disabled = true;
  try {
    const updated = await api(`/tickets/${ticket.id}`, {
      method: "PATCH",
      body: { status: next },
    });
    showMessage(`#${ticket.id} ticketaren egoera: ${updated.status}`, "ok");
    await loadTickets();
  } catch (error) {
    select.value = previous;
    showMessage(error.message, "error");
  } finally {
    select.disabled = false;
  }
}

async function removeTicket(ticket) {
  if (!window.confirm(`Ezabatu "${ticket.title}"?`)) {
    return;
  }
  try {
    await api(`/tickets/${ticket.id}`, { method: "DELETE" });
    showMessage(`#${ticket.id} ticket-a ezabatu da`, "ok");
    await loadTickets();
  } catch (error) {
    showMessage(error.message, "error");
  }
}

/* ------------------------------------------------------------------- Hasiera */

els.createForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(els.createForm);
  const payload = {
    title: String(data.get("title") ?? ""),
    description: String(data.get("description") ?? ""),
    status: String(data.get("status")),
    priority: String(data.get("priority")),
    assignee: String(data.get("assignee") ?? "").trim() || null,
  };

  try {
    const created = await api("/tickets", { method: "POST", body: payload });
    showMessage(`#${created.id} ticket-a sortu da`, "ok");
    els.createForm.reset();
    await loadTickets();
  } catch (error) {
    showMessage(error.message, "error");
  }
});

els.filterForm.addEventListener("submit", (event) => {
  event.preventDefault();
  loadTickets();
});

els.filterForm.addEventListener("reset", () => {
  window.setTimeout(loadTickets, 0);
});

els.refresh.addEventListener("click", loadTickets);

els.clearLog.addEventListener("click", () => {
  logEntries.length = 0;
  els.log.textContent = "Oraindik API deirik ez.";
});

function showWarning(text) {
  els.warning.textContent = text;
  els.warning.hidden = false;
}

async function checkApi() {
  if (window.location.protocol === "file:") {
    showWarning(
      "Orria fitxategi gisa ireki da (file://). APIaren helbidea ireki: " +
        "http://127.0.0.1:8000/ui/ — `uvicorn app.main:app --reload` martxan duelarik."
    );
    return;
  }

  try {
    // Ez da logaritzen: osasun-egiaztapenak ez luke zarata egin behar.
    const response = await fetch(apiUrl("/health"), {
      headers: { Accept: "application/json" },
    });
    const payload = await response.json();
    if (response.ok && payload && payload.status === "ok") {
      return;
    }
  } catch {
    // Azpian abisua erakusten da.
  }

  showWarning(
    `APIa ez da aurkitu hemen: ${apiUrl("/health")}. Ziurrenik UIa ez da ` +
      "FastAPI-tik zerbitzatzen ari. Ireki http://127.0.0.1:8000/ui/."
  );
}

loadTickets();
checkApi();
