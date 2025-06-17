from flask import Flask
from dotenv import dotenv_values
from routes import init_routes
from flask_bootstrap import Bootstrap
#from prometheus_flask_exporter import PrometheusMetrics
from database import init_database
from waitress import serve
import logging
import os
import argparse

app = Flask(__name__)
config = dotenv_values()
app.config.update(config)
init_routes(app)
Bootstrap(app)
init_database(app)
#metrics = PrometheusMetrics(app)



logger = logging.getLogger('waitress')
logger.setLevel(logging.INFO)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("-e",
                        "--environment",
                        type=str,
                        help="Environment to build",
                        choices=['prod', 'debug'],
                        required=True)

    args = parser.parse_args()

    if args.environment == 'debug':
        app.run(debug=False)
    else:
        serve(app, host='0.0.0.0', port=int(os.getenv('WEBAPP_PORT', 5000)))


