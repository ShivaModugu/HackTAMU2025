import math

from flask import Blueprint, request, jsonify
from db import Database
from mysql.connector import Error

vehicle_route = Blueprint('vehicle', __name__)
db = None  # Define a placeholder for the db instance


class RequestValidationError(Exception):
    pass


@vehicle_route.errorhandler(RequestValidationError)
def handle_request_validation_error(error):
    return jsonify({"message": str(error)}), 400


def init_blueprint(database):
    """Initialize the blueprint with a database instance."""
    global db
    db = database


def get_request_data(allowed_fields=(), required=True):
    if not request.data and not required:
        return {}

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise RequestValidationError("Request body must be a JSON object.")

    unexpected_fields = sorted(set(data) - set(allowed_fields))
    if unexpected_fields:
        unexpected = ", ".join(f"'{field}'" for field in unexpected_fields)
        allowed = ", ".join(f"'{field}'" for field in allowed_fields)
        if allowed:
            message = f"Unexpected field(s): {unexpected}. Allowed fields: {allowed}."
        else:
            message = f"This endpoint does not accept fields; received: {unexpected}."
        raise RequestValidationError(message)

    return data


def get_request_values(*field_names):
    data = get_request_data(field_names)
    return tuple(data.get(field_name) for field_name in field_names)


VEHICLE_FIELDS = (
    "Name",
    "Model_Year",
    "Starting_Price",
    "Local_MPG",
    "Highway_MPG",
    "Fuel_Type",
    "Car_Engine",
    "Color",
    "Vehicle_Type",
    "Car_Image_Link"
)
REQUIRED_VEHICLE_FIELDS = (
    "Name",
    "Model_Year",
    "Starting_Price",
    "Fuel_Type",
    "Car_Engine",
    "Color",
    "Vehicle_Type",
)
TEXT_VEHICLE_FIELDS = (
    "Name",
    "Fuel_Type",
    "Car_Engine",
    "Color",
    "Vehicle_Type",
)
NUMERIC_VEHICLE_FIELDS = (
    "Starting_Price",
    "Local_MPG",
    "Highway_MPG"
)

@vehicle_route.route ('/get_vehicle_by_car_engine' , methods=['GET'])
def get_cars_by_car_engine():
    (car_engine,) = get_request_values('Car_Engine')
    try:
        # Call the stored procedure
        query = """CALL GetCarsByCarEngine(%s)"""
        result = db.execute_query(query, (car_engine,), fetchall=True)

        if result:
            return jsonify({
                "Vehicles": result
            }), 200
        else:
            return jsonify({
                "message": "No cars found. "
            }), 404

    except Exception as e:
        return jsonify({
            "message": f"Failed to fetch cars: {str(e)}"
        }), 500

# 
@vehicle_route.route ('/get_cars_by_fuel_type' , methods=['GET'])
def get_cars_by_fuel_type():
    (fuel_type,) = get_request_values('Fuel_type')
    try:
        # Call the stored procedure
        query = """CALL GetCarsByFuelType(%s)"""
        result = db.execute_query(query, (fuel_type,), fetchall=True)

        if result:
            return jsonify({
                "Vehicles": result
            }), 200
        else:
            return jsonify({
                "message": "No cars found. "
            }), 404

    except Exception as e:
        return jsonify({
            "message": f"Failed to fetch cars: {str(e)}"
        }), 500
    


#
@vehicle_route.route ('/get_cars_by_filter' , methods=['GET'])
def get_cars_by_filter():
    min_price, max_price, color_combo, vehicle_type = get_request_values(
        'Min_Price',
        'Max_Price',
        'Color_Combo',
        'Vehicle_Type',
    )
    try:
        # Call the stored procedure
        query = """CALL GetCarsByFilter(%s,%s,%s,%s)"""
        result = db.execute_query(query, (
            min_price,
            max_price,
            color_combo,
            vehicle_type,
        ), fetchall=True)

        if result:
            return jsonify({
                "Vehicles": result
            }), 200
        else:
            return jsonify({
                "message": "No cars found. "
            }), 404

    except Exception as e:
        return jsonify({
            "message": f"Failed to fetch cars: {str(e)}"
        }), 500
    


# 
@vehicle_route.route ('/get_cars_by_score' , methods=['GET'])
def get_cars_by_score():
    color_combo, vehicle_type, min_price, max_price = get_request_values(
        'Colors',
        'Vehicle_Type',
        'Min_Price',
        'Max_Price',
    )

    try:
        # Call the stored procedure
        query = """CALL GetVehicleByScore(%s, %s, %s, %s)"""
        result = db.execute_query(query, (
            color_combo,
            vehicle_type,
            min_price,
            max_price,
        ), fetchall=True)

        if result:
            return jsonify({
                "Vehicles": result
            }), 200
        else:
            return jsonify({
                "message": "No cars found. "
            }), 404

    except Exception as e:
        return jsonify({
            "message": f"Failed to fetch cars: {str(e)}"
        }), 500
    

# 
@vehicle_route.post('/search')
def search_vehicles():
    (
        color_combo,
        vehicle_type_v,
        min_price,
        max_price,
        fuel_type_v,
        local_mpg_v,
        highway_mpog,
        model_year,
    ) = get_request_values(
        'Colors',
        'Vehicle_Type',
        'Min_Price',
        'Max_Price',
        'Fuel_Type',
        'Local_MPG',
        'Highway_MPG',
        'Model_Year',
    )

    try:
        # Call the stored procedure
        query = """CALL GetVehicleByScoreAdvanced(%s, %s, %s, %s, %s, %s, %s, %s)"""
        result = db.execute_query(query, (color_combo,
            vehicle_type_v,
            min_price,
            max_price,
            fuel_type_v,
            local_mpg_v,
            highway_mpog,
            model_year), fetchall=True)

        if result:
            return jsonify({
                "Vehicles": result
            }), 200
        else:
            return jsonify({
                "message": "No cars found."
            }), 404

    except Exception as e:
        return jsonify({
            "message": f"Failed to fetch cars: {str(e)}"
        }), 500

@vehicle_route.post('/details')
def get_vehicle_details():
    (sku_ids,) = get_request_values('Sku_ids')

    if not sku_ids:
        return jsonify({
            "message": "No SKU IDs provided."
        }), 400

    try:
        # Call the stored procedure with the selected SKU IDs
        query = """CALL GetVehicleDetailsBySKU(%s)"""
        result = db.execute_query(query, (sku_ids,), fetchall=True)

        if result:
            return jsonify({
                "Vehicles": result
            }), 200
        else:
            return jsonify({
                "message": "No vehicle details found for the provided SKU IDs."
            }), 404

    except Exception as e:
        return jsonify({
            "message": f"Failed to fetch vehicle details: {str(e)}"
        }), 500


@vehicle_route.get('/get_all_vehicles')
@vehicle_route.get('/vehicles')
def get_all_vehicles():
    get_request_data(required=False)
    try:
        result = db.execute_query(
            "SELECT * FROM Sku ORDER BY SKU_ID",
            fetchall=True,
        )

        if result:
            return jsonify({
                "vehicles": result
            }), 200
        else:
            return jsonify({
                "message": "No vehicles found."
            }), 404

    except Exception as e:
        # Handle any errors
        return jsonify({
            "message": f"Failed to fetch vehicles: {str(e)}"
        }), 500


@vehicle_route.post('/vehicles')
def create_vehicle():
    payload = get_request_data(VEHICLE_FIELDS)
    missing_fields = [
        field for field in REQUIRED_VEHICLE_FIELDS if field not in payload
    ]
    if missing_fields:
        missing = ", ".join(f"'{field}'" for field in missing_fields)
        raise RequestValidationError(f"Missing required field(s): {missing}.")

    for field in TEXT_VEHICLE_FIELDS:
        if not isinstance(payload[field], str) or not payload[field].strip():
            raise RequestValidationError(
                f"Field '{field}' must be a non-empty string."
            )

    if type(payload["Model_Year"]) is not int:
        raise RequestValidationError("Field 'Model_Year' must be an integer.")

    for field in NUMERIC_VEHICLE_FIELDS:
        value = payload.get(field)
        if value is not None and (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise RequestValidationError(f"Field '{field}' must be numeric.")

    image_link = payload.get("Car_Image_Link")
    if image_link is not None and not isinstance(image_link, str):
        raise RequestValidationError(
            "Field 'Car_Image_Link' must be a string or null."
        )

    if "Rating" in payload and payload["Rating"] is None:
        raise RequestValidationError("Field 'Rating' must be numeric.")

    vehicle = {
        field: payload.get(field)
        for field in VEHICLE_FIELDS
    }
    vehicle["Rating"] = payload.get("Rating", 100)

    columns = ", ".join(f"`{field}`" for field in VEHICLE_FIELDS)
    placeholders = ", ".join("%s" for _ in VEHICLE_FIELDS)
    query = f"INSERT INTO Sku ({columns}) VALUES ({placeholders})"
    values = tuple(vehicle[field] for field in VEHICLE_FIELDS)

    try:
        sku_id = db.execute_query(
            query,
            values,
            return_lastrowid=True,
        )
        vehicle["SKU_ID"] = sku_id
        return jsonify({"vehicle": vehicle}), 201
    except Error as error:
        return jsonify({"message": f"Failed to create vehicle: {error}"}), 500
