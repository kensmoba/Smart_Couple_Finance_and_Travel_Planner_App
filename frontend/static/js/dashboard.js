/**
 * Dashboard page controller: loads Pandas summary & Dream Savings goals.
 */
async function loadDashboard() {
  try {
    const summary = await apiRequest("/api/finance/summary");
    document.getElementById("shared-balance").textContent = formatIDR(summary.shared_balance);
    document.getElementById("total-income").textContent = formatIDR(summary.total_income);
    document.getElementById("total-expense").textContent = formatIDR(summary.total_monthly_expense);

    const catList = document.getElementById("category-breakdown");
    const entries = Object.entries(summary.expense_by_category);
    catList.innerHTML = entries.length
      ? entries.map(([cat, val]) => `<li><span>${cat}</span><strong>${formatIDR(val)}</strong></li>`).join("")
      : `<li class="muted">Belum ada pengeluaran bulan ini.</li>`;

    const goalsDiv = document.getElementById("dream-savings-list");
    goalsDiv.innerHTML = summary.dream_savings.length
      ? summary.dream_savings
          .map(
            (g) => `
          <div style="margin-bottom: 0.9rem;">
            <div style="display:flex; justify-content:space-between;">
              <strong>${g.goal_name}</strong>
              <span>${g.progress_percentage}%</span>
            </div>
            <div class="progress-bar"><div class="progress-fill" style="width:${g.progress_percentage}%"></div></div>
            <small class="muted">${formatIDR(g.current_amount)} / ${formatIDR(g.target_amount)}</small>
          </div>`
          )
          .join("")
      : `<p class="muted">Belum ada target Tabungan Impian.</p>`;
  } catch (err) {
    console.error("Gagal memuat dashboard:", err);
  }
}

document.getElementById("dream-goal-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  await apiRequest("/api/finance/budgets", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: document.getElementById("goal-name").value,
      category: "Tabungan Impian",
      target_amount: Number(document.getElementById("goal-target").value),
      current_amount: Number(document.getElementById("goal-current").value || 0),
      period: "goal",
    }),
  });
  e.target.reset();
  await loadDashboard();
});

loadDashboard();
