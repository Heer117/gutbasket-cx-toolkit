function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// Tabs
document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
  });
});

async function loadStats() {
  const res = await fetch("/api/stats");
  const data = await res.json();
  document.getElementById("stat-orders").textContent = data.total_orders;
  document.getElementById("stat-tickets").textContent = data.open_tickets;
  document.getElementById("stat-delayed").textContent = data.delayed_orders;
  document.getElementById("stat-multi").textContent = data.multi_ticket_customers;
}

function renderFlags(item) {
  const flags = [];
  if (item.is_delayed) {
    flags.push('<span class="badge badge-warn">Shipped &gt; 7 days</span>');
  }
  if (item.multi_open_tickets) {
    flags.push(`<span class="badge badge-alert">${item.open_ticket_count} Open Tickets</span>`);
  }
  return flags.join(" ");
}

function renderOrdersTable(orders) {
  if (!orders.length) {
    return '<p class="muted">No matching orders found.</p>';
  }
  const rows = orders
    .map(
      (o) => `
      <tr>
        <td><strong>${esc(o.order_id)}</strong></td>
        <td>${esc(o.customer_name)}<br><span class="muted">${esc(o.customer_phone)}</span></td>
        <td>${esc(o.created_at.replace("T", " "))}</td>
        <td><span class="badge badge-neutral">${esc(o.status)}</span></td>
        <td>${esc(o.courier || "—")}<br><span class="muted">${esc(o.awb || "—")}</span></td>
        <td>${esc(o.items)} (₹${esc(o.total)})</td>
        <td>${renderFlags(o) || '<span class="badge badge-ok">OK</span>'}</td>
      </tr>`
    )
    .join("");

  return `
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Order ID</th>
            <th>Customer</th>
            <th>Created At</th>
            <th>Status</th>
            <th>Courier / AWB</th>
            <th>Items</th>
            <th>Flags</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    </div>`;
}

document.getElementById("search-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const q = document.getElementById("search-input").value.trim();
  const container = document.getElementById("search-results");
  if (!q) {
    container.innerHTML = "";
    return;
  }
  container.innerHTML = '<p class="muted">Searching...</p>';
  const res = await fetch(`/api/orders/search?q=${encodeURIComponent(q)}`);
  const data = await res.json();
  container.innerHTML =
    `<p class="muted">Showing <strong>${data.orders.length}</strong> order(s) for <strong>${data.matched_phones.length}</strong> customer(s), newest first.</p>` +
    renderOrdersTable(data.orders);
});

document.getElementById("clear-search").addEventListener("click", () => {
  document.getElementById("search-input").value = "";
  document.getElementById("search-results").innerHTML = "";
});

async function loadTickets() {
  const res = await fetch("/api/tickets");
  const data = await res.json();
  const list = document.getElementById("tickets-list");
  document.getElementById("ticket-count-label").textContent = `${data.tickets.length} open`;

  if (!data.tickets.length) {
    list.innerHTML = '<p class="muted">All tickets resolved!</p>';
    return;
  }

  list.innerHTML = data.tickets
    .map((t) => {
      const ord = t.latest_order;
      const delayed = ord && ord.is_delayed;
      const isFlagged = delayed || t.multi_open_tickets;
      const orderSummary = ord
        ? `Latest order: <strong>${esc(ord.order_id)}</strong> · ${esc(ord.status)} · ${esc(ord.items)} (${esc(ord.courier || "unassigned")} ${esc(ord.awb || "")})`
        : "No orders found for this phone number.";

      return `
        <div class="ticket-card ${isFlagged ? "flagged" : ""}" id="ticket-${esc(t.ticket_id)}">
          <div class="ticket-top">
            <div>
              <strong>${esc(t.ticket_id)}</strong> · ${esc(t.customer_phone)} ·
              <span class="badge badge-neutral">${esc(t.channel)}</span>
            </div>
            <div>
              ${delayed ? '<span class="badge badge-warn">Shipped &gt; 7 days</span>' : ""}
              ${t.multi_open_tickets ? `<span class="badge badge-alert">${t.open_ticket_count} Open Tickets</span>` : ""}
            </div>
          </div>
          <div class="ticket-msg">"${esc(t.message)}"</div>
          <div class="ticket-order">${orderSummary}</div>
          <textarea class="reply-box" id="reply-${esc(t.ticket_id)}">${esc(t.suggested_reply)}</textarea>
          <button type="button" class="btn-primary send-reply-btn" data-id="${esc(t.ticket_id)}">Send Reply &amp; Resolve</button>
        </div>`;
    })
    .join("");

  document.querySelectorAll(".send-reply-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.dataset.id;
      const text = document.getElementById(`reply-${id}`).value.trim();
      if (!text) return;
      btn.disabled = true;
      btn.textContent = "Sending...";
      const resp = await fetch(`/api/tickets/${encodeURIComponent(id)}/reply`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reply_text: text }),
      });
      if (resp.ok) {
        await Promise.all([loadStats(), loadTickets()]);
      } else {
        btn.disabled = false;
        btn.textContent = "Send Reply & Resolve";
      }
    });
  });
}

// Brew Buddy tab
document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.getElementById("bb-input").value = chip.dataset.q;
    document.getElementById("bb-form").dispatchEvent(new Event("submit"));
  });
});

document.getElementById("bb-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const q = document.getElementById("bb-input").value.trim();
  const out = document.getElementById("bb-output");
  if (!q) return;
  out.innerHTML = '<p class="muted">Thinking...</p>';
  const res = await fetch("/api/brew-buddy/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: q }),
  });
  const data = await res.json();
  if (!res.ok) {
    out.innerHTML = `<div class="bb-answer"><span class="badge badge-alert">Error</span> ${esc(data.detail || "Request failed")}</div>`;
    return;
  }
  out.innerHTML = `
    <div class="bb-answer">
      <div>${esc(data.answer)}</div>
      <div class="bb-meta">
        Strategy: <strong>${esc(data.strategy)}</strong> ·
        Model: <strong>${esc(data.model)}</strong> ·
        Tokens: <strong>${data.input_tokens} in / ${data.output_tokens} out</strong> ·
        Latency: <strong>${data.latency_s}s</strong>
      </div>
    </div>`;
});

loadStats();
loadTickets();
