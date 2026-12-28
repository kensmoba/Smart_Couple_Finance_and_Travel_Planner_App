/**
 * Transactions, Split Bill, and OCR Receipt Scanner controller.
 */
async function loadTransactions() {
  const tbody = document.getElementById("transactions-tbody");
  try {
    const items = await apiRequest("/api/finance/transactions");
    if (!items.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="muted">Belum ada transaksi tercatat.</td></tr>`;
      return;
    }
    tbody.innerHTML = items
      .map(
        (tx) => `
      <tr>
        <td>${tx.transaction_date}</td>
        <td>${tx.title}</td>
        <td>${tx.category}</td>
        <td>${tx.transaction_type}</td>
        <td>${tx.paid_by}</td>
        <td>${formatIDR(tx.amount)}</td>
        <td><button class="btn btn-danger-sm" onclick="removeTx(${tx.id})">Hapus</button></td>
      </tr>`
      )
      .join("");
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="text-danger">${err.message}</td></tr>`;
  }
}

async function removeTx(id) {
  await apiRequest(`/api/finance/transactions/${id}`, { method: "DELETE" });
  await loadTransactions();
}

document.getElementById("transaction-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  await apiRequest("/api/finance/transactions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title: document.getElementById("tx-title").value,
      amount: Number(document.getElementById("tx-amount").value),
      transaction_type: document.getElementById("tx-type").value,
      category: document.getElementById("tx-category").value,
      paid_by: document.getElementById("tx-paid-by").value,
      partner_a_ratio: Number(document.getElementById("tx-ratio").value || 50),
    }),
  });
  e.target.reset();
  await loadTransactions();
});

document.getElementById("ocr-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const fileInput = document.getElementById("receipt-file");
  const resultBox = document.getElementById("ocr-result");
  if (!fileInput.files.length) return;

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  try {
    const res = await apiRequest("/api/ocr/scan-receipt", { method: "POST", body: formData });
    resultBox.textContent = JSON.stringify(res, null, 2);
    // Auto-fill transaction form with extracted merchant & total
    if (res.merchant_name) document.getElementById("tx-title").value = res.merchant_name;
    if (res.total_amount > 0) document.getElementById("tx-amount").value = res.total_amount;
  } catch (err) {
    resultBox.textContent = `Error: ${err.message}`;
  }
});

document.getElementById("split-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const res = await apiRequest("/api/finance/split-bill", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      total_amount: Number(document.getElementById("split-total").value),
      split_mode: document.getElementById("split-mode").value,
      partner_a_percentage: Number(document.getElementById("split-pct").value || 50),
    }),
  });
  document.getElementById("split-result").innerHTML = `
    <p><strong>${res.partner_a_name} (${res.partner_a_percentage}%):</strong> ${formatIDR(res.partner_a_share)}</p>
    <p><strong>${res.partner_b_name} (${res.partner_b_percentage}%):</strong> ${formatIDR(res.partner_b_share)}</p>
    <p class="text-success">${res.settlement_summary}</p>
  `;
});

loadTransactions();
