
let approvalId = null;

function setText(id, value) {
    document.getElementById(id).textContent = value;
}


function displayMetrics(prefix, data) {
    const available = data.total_requests > 0;

    setText(prefix + "-total", data.total_requests);

    setText(prefix + "-success",
        available ? data.success_rate + "%" : "No data");

    setText(prefix + "-errors",
        available ? data.error_rate + "%" : "No data");

    setText(prefix + "-latency",
        available ? data.average_latency + " ms" : "No data");

    document.getElementById(prefix + "-bar").style.width =
        data.error_rate + "%";
}


async function updateDashboard() {
    const risk = document.getElementById("risk");
    const connection = document.getElementById("connection");
    const flag = document.getElementById("flag");

    try {
        const [metricsResponse, flagResponse] = await Promise.all([
            fetch("/api/metrics"),
            fetch("/api/flag-status")
        ]);

        if (!metricsResponse.ok || !flagResponse.ok) {
            throw new Error("API connection failed");
        }

        const metrics = await metricsResponse.json();
        const flagData = await flagResponse.json();

        const overall = metrics.overall;
        const stable = metrics.stable_checkout;
        const experimental = metrics.experimental_checkout;

        setText("total", overall.total_requests);

        setText("success", overall.total_requests
            ? overall.success_rate + "%" : "--");

        setText("errors", overall.total_requests
            ? overall.error_rate + "%" : "--");

        setText("latency", overall.total_requests
            ? overall.average_latency + " ms" : "--");

        displayMetrics("old", stable);
        displayMetrics("new", experimental);

        flag.textContent = flagData.enabled ? "● ON" : "● OFF";

        flag.className = flagData.enabled
            ? "pill green" : "pill";

        connection.textContent = "● Connected";
        connection.className = "pill green";

        const sufficientData =
            stable.total_requests >= 20 &&
            experimental.total_requests >= 20;

        const highRisk =
            experimental.error_rate > 15 &&
            experimental.error_rate > stable.error_rate + 10;

        if (!flagData.enabled) {

            risk.className = "incident-box";

            risk.textContent =
                "Stable checkout is currently active.";

            setText("recommendation",
                "Experimental feature is disabled. " +
                "Review recovery results if available.");

        } else if (!sufficientData) {

            risk.className = "incident-box";

            risk.textContent = "Collecting performance data.";

            setText("recommendation",
                "At least 20 requests from each version are required.");

        } else if (highRisk) {

            risk.className = "incident-box critical";

            risk.textContent =
                "CRITICAL: High error rate detected in new_checkout.";

            setText("recommendation",
                "Experimental checkout has a " +
                experimental.error_rate +
                "% error rate compared with " +
                stable.error_rate +
                "% for stable checkout. Analyse the incident.");

        } else {

            risk.className = "incident-box";

            risk.textContent = "No critical threshold exceeded.";

            setText("recommendation",
                "Continue monitoring the experimental checkout.");
        }

        setText("updated",
            "Last updated: " + new Date().toLocaleTimeString());

    } catch (error) {

        connection.textContent = "● Disconnected";
        connection.className = "pill red";

        flag.textContent = "Unknown";
        flag.className = "pill";

        risk.className = "incident-box";

        risk.textContent =
            "Unable to retrieve live monitoring data.";

        setText("recommendation",
            "Check Flask server and Flagsmith connection.");
    }
}


async function analyzeIncident() {

    const button = document.getElementById("analyze-btn");
    const output = document.getElementById("ai-output");
    const panel = document.getElementById("approval-panel");

    approvalId = null;
    panel.hidden = true;

    document.getElementById("recovery-panel").hidden = true;

    setText("rollback-result", "");

    button.disabled = true;
    button.textContent = "Analysing...";

    output.textContent =
        "AI agent is analysing live performance data...";

    output.style.color = "#a5b4fc";

    try {

        const response = await fetch("/api/analyze", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        output.textContent = data.analysis;
        output.style.color = "#e2e8f0";

        approvalId = data.approval_id;

        if (approvalId) {
            panel.hidden = false;
        }

    } catch (error) {

        output.textContent = error.message;
        output.style.color = "#f87171";

    } finally {

        button.disabled = false;
        button.textContent = "✨ Analyse Incident";
    }
}


async function submitDecision(action) {

    if (!approvalId) return;

    if (action === "approve") {

        const confirmed = confirm(
            "Disable new_checkout in Flagsmith?"
        );

        if (!confirmed) return;
    }

    const result = document.getElementById("rollback-result");
    const approve = document.getElementById("approve-btn");
    const reject = document.getElementById("reject-btn");
    const analyze = document.getElementById("analyze-btn");

    approve.disabled = true;
    reject.disabled = true;
    analyze.disabled = true;

    result.style.color = "#a5b4fc";

    result.textContent = action === "approve"
        ? "Executing rollback and testing recovery..."
        : "Processing rejection...";

    try {

        const response = await fetch("/api/decision", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                action: action,
                approval_id: approvalId
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        result.textContent = data.message;

        result.style.color = action === "reject"
            ? "#facc15"
            : data.recovered ? "#4ade80" : "#facc15";

        if (data.before && data.after) {
            displayRecovery(data);
        }

    } catch (error) {

        result.textContent = error.message;
        result.style.color = "#f87171";

    } finally {

        approvalId = null;

        document.getElementById("approval-panel").hidden = true;

        approve.disabled = false;
        reject.disabled = false;
        analyze.disabled = false;

        await updateDashboard();
        await loadIncidentHistory();
    }
}


// Recovery Verification Report

function displayRecovery(data) {

    const before = data.before;
    const after = data.after;

    const panel = document.getElementById("recovery-panel");
    const status = document.getElementById("recovery-status");

    panel.hidden = false;

    status.className = data.recovered
        ? "incident-box healthy"
        : "incident-box";

    status.textContent = data.recovered
        ? "✓ Application successfully recovered!"
        : "Rollback completed. Further monitoring required.";

    setText("before-error", before.error_rate + "%");
    setText("before-success", before.success_rate + "%");
    setText("before-latency", before.average_latency + " ms");

    setText("after-error", after.error_rate + "%");
    setText("after-success", after.success_rate + "%");
    setText("after-latency", after.average_latency + " ms");

    setText("recovery-requests", after.total_requests);

    const errorReduction = before.error_rate > 0
        ? ((before.error_rate - after.error_rate)
            / before.error_rate * 100).toFixed(1) + "%"
        : "N/A";

    const latencyImprovement = before.average_latency > 0
        ? ((before.average_latency - after.average_latency)
            / before.average_latency * 100).toFixed(1) + "%"
        : "N/A";

    setText("error-reduction", errorReduction);

    setText("latency-improvement", latencyImprovement);

    panel.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


// Permanent Incident History

function historyMessage(message) {

    const tbody = document.getElementById("history-body");

    tbody.replaceChildren();

    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = 5;
    cell.textContent = message;

    row.appendChild(cell);
    tbody.appendChild(row);
}


async function loadIncidentHistory() {

    const tbody = document.getElementById("history-body");

    try {

        const response = await fetch("/api/incidents");

        if (!response.ok) {
            throw new Error("History API failed");
        }

        const incidents = await response.json();

        tbody.replaceChildren();

        if (incidents.length === 0) {

            historyMessage("No incidents recorded yet.");
            return;
        }

        incidents.forEach(incident => {

            const row = document.createElement("tr");

            const values = [
                new Date(incident.timestamp).toLocaleString(),
                incident.feature,
                incident.action,
                incident.status,
                incident.details
            ];

            values.forEach((value, index) => {

                const cell = document.createElement("td");

                cell.textContent = value ?? "";

                if (index === 3) {

                    if (value === "Recovered" ||
                        value === "Successful") {

                        cell.className = "status-success";

                    } else if (value === "Rejected" ||
                               value === "Needs Monitoring") {

                        cell.className = "status-warning";

                    } else {

                        cell.className = "status-failed";
                    }
                }

                row.appendChild(cell);
            });

            tbody.appendChild(row);
        });

    } catch (error) {

        historyMessage("Unable to load incident history.");
    }
}


async function pollDashboard() {

    await updateDashboard();
    await loadIncidentHistory();

    setTimeout(pollDashboard, 5000);
}

pollDashboard();



async function generateTraffic() {

    const button = document.getElementById("simulate-btn");
    const status = document.getElementById("simulation-status");
    const progress = document.getElementById("simulation-progress");
    const result = document.getElementById("simulation-result");
    const analyze = document.getElementById("analyze-btn");

    button.disabled = true;
    analyze.disabled = true;
    button.textContent = "Generating Traffic...";

    status.textContent = "Simulation running";
    status.style.color = "#a5b4fc";

    progress.hidden = false;
    result.textContent = "";

    try {

        const response = await fetch("/api/simulate", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        status.textContent = "Simulation completed";
        status.style.color = "#4ade80";

        result.style.color = "#4ade80";

        result.textContent =
            "Total Requests: " + data.total +
            " | Successful: " + data.successful +
            " | Failed: " + data.failed;

        await updateDashboard();

    } catch (error) {

        status.textContent = "Simulation failed";
        status.style.color = "#f87171";

        result.textContent = error.message;
        result.style.color = "#f87171";

    } finally {

        progress.hidden = true;

        button.disabled = false;
        analyze.disabled = false;
        button.textContent = "▶ Generate Traffic";
    }
}
