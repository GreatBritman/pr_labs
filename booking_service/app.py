from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

CAR_SERVICE = "http://car_service:5001"

bookings = {}
next_booking_id = 1


@app.route("/bookings", methods=["GET"])
def get_bookings():
    return jsonify(list(bookings.values()))


@app.route("/bookings/<int:booking_id>", methods=["GET"])
def get_booking(booking_id):
    booking = bookings.get(booking_id)
    if not booking:
        return jsonify({"error": "Booking not found"}), 404
    return jsonify(booking)


@app.route("/bookings", methods=["POST"])
def create_booking():
    global next_booking_id
    data = request.get_json()
    required = ["car_id", "client", "start_date", "end_date"]
    if not data or not all(k in data for k in required):
        return jsonify({"error": f"Required fields: {required}"}), 400

    # Спрашиваем у Car Service доступна ли машина
    car_resp = requests.get(f"{CAR_SERVICE}/cars/{data['car_id']}")
    if car_resp.status_code == 404:
        return jsonify({"error": "Car not found in Car Service"}), 404

    car = car_resp.json()
    if car["status"] == "rented":
        return jsonify({"error": "Car is already rented"}), 409

    # Меняем статус машины на rented через Car Service
    requests.put(f"{CAR_SERVICE}/cars/{data['car_id']}", json={"status": "rented"})

    booking = {
        "id": next_booking_id,
        "car_id": data["car_id"],
        "client": data["client"],
        "start_date": data["start_date"],
        "end_date": data["end_date"],
    }
    bookings[next_booking_id] = booking
    next_booking_id += 1
    return jsonify(booking), 201


@app.route("/bookings/<int:booking_id>", methods=["PUT"])
def update_booking(booking_id):
    if booking_id not in bookings:
        return jsonify({"error": "Booking not found"}), 404
    data = request.get_json()
    bookings[booking_id].update(data)
    return jsonify(bookings[booking_id])


@app.route("/bookings/<int:booking_id>", methods=["DELETE"])
def delete_booking(booking_id):
    if booking_id not in bookings:
        return jsonify({"error": "Booking not found"}), 404
    deleted = bookings.pop(booking_id)

    # Освобождаем машину в Car Service
    requests.put(f"{CAR_SERVICE}/cars/{deleted['car_id']}", json={"status": "available"})

    return jsonify({"deleted": deleted})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
