const form = document.querySelector("#estimate-form");
const errorMessage = document.querySelector("#form-error");
const submitButton = form.querySelector('button[type="submit"]');

const currency = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

function showCosts(result) {
  const amounts = {
    storage: result.storage,
    bandwidth: result.bandwidth,
    compute: result.compute,
  };
  const maximum = Math.max(...Object.values(amounts), 0);

  document.querySelector("#total-cost").textContent = currency.format(result.total);
  document.querySelector("#per-stream-cost").textContent = currency.format(result.per_stream);

  Object.entries(amounts).forEach(([name, amount]) => {
    document.querySelector(`#${name}-cost`).textContent = currency.format(amount);
    document.querySelector(`#chart-${name}`).textContent = currency.format(amount);
    const bar = document.querySelector(`[data-cost="${name}"] .chart-bar`);
    const percentage = maximum === 0 ? 0 : (amount / maximum) * 100;
    bar.style.width = `${percentage}%`;
  });

  document.querySelector("#result-status").textContent =
    "Estimate updated using illustrative rates. Actual cloud bills may vary.";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorMessage.hidden = true;
  errorMessage.textContent = "";

  if (!form.reportValidity()) return;

  const payload = Object.fromEntries(new FormData(form).entries());
  for (const [name, value] of Object.entries(payload)) {
    payload[name] = Number(value);
  }

  submitButton.disabled = true;
  submitButton.querySelector("span:first-child").textContent = "Calculating...";

  try {
    const response = await fetch("/api/estimate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.error || "Unable to calculate this estimate.");
    }

    showCosts(result);
  } catch (error) {
    errorMessage.textContent = error.message || "Could not reach the estimator. Please try again.";
    errorMessage.hidden = false;
  } finally {
    submitButton.disabled = false;
    submitButton.querySelector("span:first-child").textContent = "Calculate estimate";
  }
});
