import atexit
import os

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from db import Database
from routes.vehicle import vehicle_route, init_blueprint
from routes.user import user_route, init_user_blueprint

load_dotenv()

db_host = os.getenv('DB_HOST')
db_user = os.getenv('DB_USER')
db_password = os.getenv('DB_PASSWORD')

db_config = {
    'dbname': 'toyota_sense',
    'user': db_user,
    'password': db_password,
    'host': db_host,
    'port': int(os.getenv('DB_PORT', '3306'))
}

app = Flask(__name__)
CORS(app)

db = Database(db_config=db_config)

# Pass the db instance to the blueprint
init_blueprint(db)
init_user_blueprint(db)

atexit.register(db.close)


app.register_blueprint(vehicle_route, url_prefix='/api/vehicle')
app.register_blueprint(user_route, url_prefix='/api/user')


@app.route('/')
def home():
    return "Hello, Hack!"

if __name__ == '__main__':
    db.connect()
    app.run(debug=True, use_reloader=False)
