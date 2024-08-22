from flask import Flask
from dotenv import dotenv_values
from routes import init_routes
from flask_bootstrap import Bootstrap
from database import init_database
#from application.authentication import create_jwt


app = Flask(__name__)    
config = dotenv_values()    
app.config.update(config)    
init_routes(app)    
Bootstrap(app)    
init_database(app)    
#create_jwt(app)


if __name__ == "__main__":
    app.run(debug=False)
    

