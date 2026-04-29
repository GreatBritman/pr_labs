from flask import Flask, jsonify, request

app = Flask(__name__)

cars = {
    1: {"id": 1, "brand": "Toyota", "model": "Camry",  "price_per_day": 50,  "status": "available"},
    2: {"id": 2, "brand": "BMW",    "model": "X5",     "price_per_day": 120, "status": "available"},
    3: {"id": 3, "brand": "Honda",  "model": "Civic",  "price_per_day": 40,  "status": "available"},
}
next_car_id = 4


@app.route("/cars", methods=["GET"])
def get_cars():
    return jsonify(list(cars.values()))


@app.route("/cars/<int:car_id>", methods=["GET"])
def get_car(car_id):
    car = cars.get(car_id)
    if not car:
        return jsonify({"error": "Car not found"}), 404
    return jsonify(car)


@app.route("/cars", methods=["POST"])
def create_car():
    global next_car_id
    data = request.get_json()
    required = ["brand", "model", "price_per_day"]
    if not data or not all(k in data for k in required):
        return jsonify({"error": f"Required fields: {required}"}), 400
    car = {
        "id": next_car_id,
        "brand": data["brand"],
        "model": data["model"],
        "price_per_day": data["price_per_day"],
        "status": "available",
    }
    cars[next_car_id] = car
    next_car_id += 1
    return jsonify(car), 201


@app.route("/cars/<int:car_id>", methods=["PUT"])
def update_car(car_id):
    if car_id not in cars:
        return jsonify({"error": "Car not found"}), 404
    data = request.get_json()
    cars[car_id].update(data)
    return jsonify(cars[car_id])


@app.route("/cars/<int:car_id>", methods=["DELETE"])
def delete_car(car_id):
    if car_id not in cars:
        return jsonify({"error": "Car not found"}), 404
    deleted = cars.pop(car_id)
    return jsonify({"deleted": deleted})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
