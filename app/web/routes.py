from flask import (
    Blueprint, 
    render_template,
    request, 
    make_response
    )
import json
from datetime import timedelta
from models.TRRresults import TRRResults
from database import get_database


bp = Blueprint("bp", __name__)


def init_routes(app):
    app.register_blueprint(bp)
    
    
def __handle_error(exception):
    return make_response(f'Error trying to handle data. Message {str(exception)}' , 400)    


@bp.route('/', methods=['GET'])
def index(): 
    return render_template('index.html') 


@bp.route('/trr/result', methods=['POST'])
def insert():
    data = request.data.decode("utf-8")
    data = json.loads(data)
    try:
        trrresult = TRRResults()
        trrresult.status = data.get("status", "ok")
        db = get_database()
        db.session.add(trrresult)
        db.session.commit()
        return make_response({"status":"Success"}, 201)
        
    except Exception as e:
        return __handle_error(e)

 
@bp.route('/trr/result', methods=['GET'])
def list():
    query = TRRResults.query
    query.filter(TRRResults.created_at >= timedelta(days=1))
    
    results = query.all()
    top_last_n = int(request.args.get('top_last_n', 0))
    if top_last_n > 0:
        results = results[-top_last_n:]

    output = [TRRResults.to_dict(result) for result in results]
    return make_response(output, 200)