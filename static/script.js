
async function loadFlagStatus() {
    const status = document.getElementById("flag-status");

    try {
        const response = await fetch("/api/flag-status");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        status.textContent = data.enabled
            ? "Experimental Checkout — ACTIVE"
            : "Stable Checkout — ACTIVE";

        status.style.color = data.enabled
            ? "#f87171"
            : "#4ade80";

    } catch (error) {
        status.textContent = "Unable to connect to Flagsmith";
    }
}

async function checkout() {
    const result = document.getElementById("result");
    const buttons = document.querySelectorAll(".product button");

    buttons.forEach(button => button.disabled = true);

    result.className = "";
    result.textContent = "Processing your order...";

    try {
        const response = await fetch("/api/checkout", {
            method: "POST"
        });

        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        result.className = data.success ? "success" : "error";

        result.textContent =
            data.message +
            " | Checkout: " + data.version +
            " | Response time: " + data.response_time + " ms";

    } catch (error) {
        result.className = "error";
        result.textContent = error.message;
    } finally {
        buttons.forEach(button => button.disabled = false);
    }

    loadFlagStatus();
}

loadFlagStatus();
setInterval(loadFlagStatus, 10000);
