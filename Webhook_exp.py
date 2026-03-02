
from flask import Flask, request, jsonify
import json
from datetime import datetime

app = Flask(__name__)

REQUEST_LOG = []  # in-memory log of all received webhooks


@app.route("/webhook", methods=["POST"])
def receive_webhook():
    """Main webhook receiver endpoint - shows raw JSON exactly as received"""
    try:
        payload = request.get_json(force=True)
        if payload is None:
            return jsonify({"error": "Empty or non-JSON body"}), 400

        index = len(REQUEST_LOG) + 1
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        REQUEST_LOG.append({
            "index": index,
            "received_at": datetime.utcnow().isoformat(),
            "payload": payload
        })

        # Print raw JSON exactly as received
        print("=" * 60)
        print(f"  WEBHOOK #{index}  |  {timestamp}")
        print("=" * 60)
        print(json.dumps(payload, indent=2))
        print("=" * 60)
        print()

        return jsonify({
            "status": "received",
            "index": index,
            "message": "Webhook received successfully"
        }), 200

    except Exception as e:
        print(f"[ERROR] Failed to process webhook: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/webhooks", methods=["GET"])
def list_webhooks():
    """View all received webhooks as JSON"""
    return jsonify({
        "total": len(REQUEST_LOG),
        "webhooks": REQUEST_LOG
    }), 200


@app.route("/webhooks/<int:index>", methods=["GET"])
def get_webhook(index: int):
    """Get a specific webhook payload by its index (1-based)"""
    entry = next((w for w in REQUEST_LOG if w["index"] == index), None)
    if not entry:
        return jsonify({"error": f"Webhook #{index} not found"}), 404
    return jsonify(entry["payload"]), 200


@app.route("/webhooks/clear", methods=["DELETE"])
def clear_webhooks():
    """Clear all received webhooks from memory"""
    REQUEST_LOG.clear()
    print("[INFO] Webhook log cleared.")
    return jsonify({"status": "cleared"}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "received_count": len(REQUEST_LOG)}), 200


if __name__ == "__main__":
    PORT = 5050
    print("=" * 60)
    print("  LOCAL WEBHOOK RECEIVER - RAW JSON MODE")
    print("=" * 60)
    print(f"  Listening on   : http://localhost:{PORT}")
    print(f"  Webhook URL    : http://localhost:{PORT}/webhook   [POST]")
    print(f"  View all logs  : http://localhost:{PORT}/webhooks  [GET]")
    print(f"  Health check   : http://localhost:{PORT}/health    [GET]")
    print("=" * 60)
    print()
    app.run(host="0.0.0.0", port=PORT, debug=True)