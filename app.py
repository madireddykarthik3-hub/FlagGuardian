
from flask import Flask, render_template, jsonify, request
from flagsmith_service import get_checkout_status, rollback_checkout
from monitor import record_event, get_metrics, get_latest_event_id
from database import save_incident, get_incidents
from ai_agent import analyze_incident
from uuid import uuid4
from threading import Lock
from concurrent.futures import ThreadPoolExecutor
import random
import time

app = Flask(__name__)

pending_approvals = {}
approval_lock = Lock()


@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/shop")
def shop():
    return render_template("shop.html")


@app.route("/api/flag-status")
def flag_status():
    try:
        enabled = get_checkout_status()

        return jsonify({
            "feature": "new_checkout",
            "enabled": enabled,
            "checkout_version": "New" if enabled else "Old"
        })

    except Exception:
        return jsonify({
            "error": "Flagsmith connection failed"
        }), 502


def process_checkout():
    enabled = get_checkout_status()
    start = time.perf_counter()

    if enabled:
        time.sleep(random.uniform(0.5, 1.5))
        success = random.random() < 0.65
        version = "New"
    else:
        time.sleep(random.uniform(0.1, 0.3))
        success = random.random() < 0.98
        version = "Old"

    latency = round(
        (time.perf_counter() - start) * 1000, 2
    )

    record_event(success, version, latency)

    return {
        "success": success,
        "version": version,
        "response_time": latency,
        "message": "Order placed successfully!" if success
                   else "Payment failed. Please try again."
    }


@app.route("/api/checkout", methods=["POST"])
def checkout():
    try:
        data = process_checkout()
        return jsonify(data), 200 if data["success"] else 503

    except Exception:
        return jsonify({
            "error": "Checkout processing failed"
        }), 502


@app.route("/api/metrics")
def metrics():
    return jsonify({
        "overall": get_metrics(),
        "stable_checkout": get_metrics("Old"),
        "experimental_checkout": get_metrics("New")
    })


@app.route("/api/analyze", methods=["POST"])
def analyze():
    try:
        stable = get_metrics("Old")
        experimental = get_metrics("New")
        enabled = get_checkout_status()

        if (stable["total_requests"] < 20 or
                experimental["total_requests"] < 20):
            return jsonify({
                "error": "Insufficient performance data."
            }), 400

        analysis = analyze_incident(
            stable, experimental, enabled
        )

        high_risk = (
            enabled
            and experimental["error_rate"] > 15
            and experimental["error_rate"] >
                stable["error_rate"] + 10
        )

        approval_id = None

        with approval_lock:
            pending_approvals.clear()

            if high_risk:
                approval_id = str(uuid4())

                pending_approvals[approval_id] = {
                    "expires": time.monotonic() + 600
                }

        return jsonify({
            "success": True,
            "analysis": analysis,
            "approval_id": approval_id
        })

    except Exception as e:
        print("AI analysis error:", e)

        return jsonify({
            "error": "AI analysis failed."
        }), 502


@app.route("/api/decision", methods=["POST"])
def decision():
    data = request.get_json(silent=True) or {}

    approval_id = data.get("approval_id")
    action = data.get("action")

    if action not in ("approve", "reject"):
        return jsonify({"error": "Invalid action"}), 400

    with approval_lock:
        approval = pending_approvals.pop(
            approval_id, None
        )

    if not approval:
        return jsonify({
            "error": "Run AI analysis again."
        }), 400

    if time.monotonic() > approval["expires"]:
        return jsonify({
            "error": "Approval expired. Analyse again."
        }), 400

    if action == "reject":

        save_incident(
            "new_checkout",
            "Rollback",
            "Rejected",
            "Developer rejected the rollback."
        )

        return jsonify({
            "success": True,
            "message": "Rollback rejected. No changes made."
        })

    rollback_verified = False

    try:
        if not get_checkout_status():
            return jsonify({
                "error": "Feature is already disabled."
            }), 409

        before = get_metrics("New")

        rollback_checkout()

        if get_checkout_status():
            raise RuntimeError("Rollback not verified")

        rollback_verified = True

        save_incident(
            "new_checkout",
            "Rollback",
            "Successful",
            "Feature disabled through Flagsmith."
        )

        # Mark the beginning of recovery testing
        latest_id = get_latest_event_id()

        # Generate 50 fresh checkout requests
        with ThreadPoolExecutor(max_workers=5) as executor:
            list(executor.map(
                lambda _: process_checkout(),
                range(50)
            ))

        after = get_metrics(after_id=latest_id)
        experimental_after = get_metrics(
            "New", after_id=latest_id
        )

        recovered = (
            not get_checkout_status()
            and after["total_requests"] >= 50
            and experimental_after["total_requests"] == 0
            and after["error_rate"] <= 10
            and after["error_rate"] < before["error_rate"]
            and after["average_latency"] <
                before["average_latency"]
        )

        status = (
            "Recovered" if recovered
            else "Needs Monitoring"
        )

        details = (
            f"Error rate: {before['error_rate']}% "
            f"to {after['error_rate']}%. "
            f"Latency: {before['average_latency']} ms "
            f"to {after['average_latency']} ms."
        )

        save_incident(
            "new_checkout",
            "Recovery Verification",
            status,
            details
        )

        return jsonify({
            "success": True,
            "message": "Rollback successful! " + status,
            "recovered": recovered,
            "before": before,
            "after": after
        })

    except Exception as e:
        print("Rollback or recovery error:", e)

        if rollback_verified:
            save_incident(
                "new_checkout",
                "Recovery Verification",
                "Failed",
                "Rollback succeeded but recovery testing failed."
            )

            return jsonify({
                "error": "Feature disabled successfully, "
                         "but recovery could not be verified."
            }), 502

        return jsonify({
            "error": "Rollback could not be verified. "
                     "Check Flagsmith before retrying."
        }), 502


@app.route("/api/incidents")
def incidents():
    return jsonify(get_incidents())


simulation_lock = Lock()


@app.route("/api/simulate", methods=["POST"])
def simulate_traffic():

    if not simulation_lock.acquire(blocking=False):
        return jsonify({
            "error": "A simulation is already running."
        }), 409

    try:
        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(
                lambda _: process_checkout(),
                range(50)
            ))

        successful = sum(r["success"] for r in results)
        failed = len(results) - successful

        return jsonify({
            "success": True,
            "total": len(results),
            "successful": successful,
            "failed": failed,
            "message": "Traffic simulation completed!"
        })

    except Exception as e:
        print("Simulation error:", e)

        return jsonify({
            "error": "Traffic simulation failed."
        }), 502

    finally:
        simulation_lock.release()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
