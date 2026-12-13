const API = "/api";
const cart = new Map();
let menuItems = [];

const money = value => `NT$ ${Number(value).toLocaleString("zh-TW")}`;
const el = id => document.getElementById(id);

function notify(message, ok=true) {
  el("notice").innerHTML = `<div class="${ok ? "notice-ok" : "notice-error"}">${message}</div>`;
  setTimeout(() => { el("notice").innerHTML = ""; }, 3500);
}

async function api(path, options={}) {
  const response = await fetch(`${API}${path}`, {
    headers: {"Content-Type":"application/json", ...(options.headers || {})},
    ...options
  });
  const result = await response.json();
  if (!response.ok || !result.success) throw new Error(result.message || "伺服器發生錯誤");
  return result.data;
}

function renderMenu() {
  el("menu-grid").innerHTML = menuItems.map(item => `
    <article class="food">
      <div class="emoji">${item.emoji}</div>
      <div style="flex:1"><small>${item.category}</small><h3>${item.name}</h3>
        <div class="food-foot"><b>${money(item.price)}</b>
          <button class="plus" data-add="${item.id}" aria-label="加入${item.name}">＋</button>
        </div>
      </div>
    </article>`).join("");
}

function renderCart() {
  const items = [...cart.entries()].map(([id, quantity]) => {
    const product = menuItems.find(item => item.id === id);
    return product ? {...product, quantity} : null;
  }).filter(Boolean);
  const count = items.reduce((sum, item) => sum + item.quantity, 0);
  const total = items.reduce((sum, item) => sum + item.price * item.quantity, 0);
  el("nav-count").textContent = count;
  el("stat-cart").textContent = count;
  el("cart-total").textContent = money(total);

  if (!items.length) {
    el("cart-list").innerHTML = '<div class="empty">🧺<br>購物車目前是空的<br>從菜單挑選喜歡的餐點吧！</div>';
    return;
  }
  el("cart-list").innerHTML = items.map(item => `
    <div class="cart-row">
      <span>${item.emoji}</span>
      <div class="cart-name"><b>${item.name}</b><small>${money(item.price)} / 份</small></div>
      <input type="number" min="1" max="99" value="${item.quantity}" data-qty="${item.id}" aria-label="${item.name}數量">
      <b>${money(item.price * item.quantity)}</b>
      <button class="remove" data-remove="${item.id}" aria-label="刪除${item.name}">×</button>
    </div>`).join("");
}

async function renderDashboard() {
  const data = await api("/dashboard");
  el("stat-orders").textContent = data.order_count;
  el("stat-revenue").textContent = money(data.revenue);
  el("stat-menu").textContent = data.menu_count;
  if (!data.recent_orders.length) {
    el("orders-list").innerHTML = '<p>目前尚無訂單，完成第一筆結帳後就會顯示。</p>';
    return;
  }
  el("orders-list").innerHTML = `<div class="table-wrap"><table>
    <thead><tr><th>訂單編號</th><th>顧客</th><th>時間</th><th>金額</th><th>狀態</th></tr></thead>
    <tbody>${data.recent_orders.map(order => `<tr>
      <td>#${String(order.id).padStart(4,"0")}</td><td>${escapeHtml(order.customer)}</td>
      <td>${order.created_at}</td><td>${money(order.total)}</td><td><span class="status">${order.status}</span></td>
    </tr>`).join("")}</tbody></table></div>`;
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"
  }[char]));
}

document.addEventListener("click", event => {
  const addId = event.target.dataset.add;
  const removeId = event.target.dataset.remove;
  if (addId) {
    const id = Number(addId);
    cart.set(id, Math.min((cart.get(id) || 0) + 1, 99));
    renderCart();
  }
  if (removeId) {
    cart.delete(Number(removeId));
    renderCart();
  }
});

document.addEventListener("change", event => {
  if (!event.target.matches("[data-qty]")) return;
  const id = Number(event.target.dataset.qty);
  const quantity = Math.max(1, Math.min(99, Number(event.target.value) || 1));
  cart.set(id, quantity);
  renderCart();
});

el("checkout-form").addEventListener("submit", async event => {
  event.preventDefault();
  const customer = el("customer").value.trim();
  const items = [...cart.entries()].map(([id, quantity]) => ({id, quantity}));
  if (!items.length) return notify("請先加入餐點再結帳。", false);
  try {
    const result = await api("/orders", {
      method: "POST",
      body: JSON.stringify({customer, items})
    });
    cart.clear();
    el("customer").value = "";
    renderCart();
    await renderDashboard();
    notify(`訂單 #${String(result.order_id).padStart(4,"0")} 建立成功！總金額 ${money(result.total)}`);
  } catch (error) {
    notify(error.message, false);
  }
});

async function start() {
  try {
    menuItems = await api("/menu");
    renderMenu();
    renderCart();
    await renderDashboard();
  } catch (error) {
    notify(`無法連線至後端：${error.message}。請確認 Flask 伺服器已啟動。`, false);
  }
}
start();
