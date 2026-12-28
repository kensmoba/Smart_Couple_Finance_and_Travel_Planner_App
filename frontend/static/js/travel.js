/**
 * Travel & Itinerary Planner page controller.
 */
async function loadTrips() {
  const container = document.getElementById("trips-list");
  try {
    const trips = await apiRequest("/api/travel/trips");
    if (!trips.length) {
      container.innerHTML = `<p class="muted">Belum ada rencana trip.</p>`;
      return;
    }

    const cards = await Promise.all(
      trips.map(async (trip) => {
        const budget = await apiRequest(`/api/travel/trips/${trip.id}/budget`);
        return `
          <div class="trip-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <strong>${trip.title}</strong>
              <button class="btn btn-danger-sm" onclick="removeTrip(${trip.id})">Hapus</button>
            </div>
            <div class="muted">${trip.destination}</div>
            <div style="margin-top:0.5rem; font-size:0.9rem;">
              Budget: <strong>${formatIDR(budget.total_budget)}</strong> |
              Estimasi: ${formatIDR(budget.total_estimated_cost)} |
              Aktual: ${formatIDR(budget.total_actual_cost)} |
              Sisa: <strong class="${budget.is_over_budget ? "text-danger" : "text-success"}">${formatIDR(budget.remaining_budget)}</strong>
            </div>
          </div>
        `;
      })
    );
    container.innerHTML = cards.join("");
  } catch (err) {
    container.innerHTML = `<p class="text-danger">${err.message}</p>`;
  }
}

async function removeTrip(id) {
  await apiRequest(`/api/travel/trips/${id}`, { method: "DELETE" });
  await loadTrips();
}

document.getElementById("trip-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  await apiRequest("/api/travel/trips", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title: document.getElementById("trip-title").value,
      destination: document.getElementById("trip-destination").value,
      total_budget: Number(document.getElementById("trip-budget").value),
    }),
  });
  e.target.reset();
  await loadTrips();
});

loadTrips();
