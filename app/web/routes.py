from flask import (
    Blueprint,
    render_template,
    request,
    make_response,
    jsonify
    )
from datetime import datetime, timedelta, timezone
from models.TRRresults import TRRResults, StatusEnum
from database import get_database
from sqlalchemy import desc

bp = Blueprint("bp", __name__)


def init_routes(app):
    app.register_blueprint(bp)


def __handle_error(exception):
    return make_response(f'Error trying to handle data. Message {str(exception)}' , 400)


@bp.route('/', methods=['GET'])
def index():
    today = datetime.now().date()
    trr = TRRResults.query.filter(TRRResults.created_at >= today).all()
    return render_template('index.html', trr=trr)


@bp.route('/about',  methods=['GET'])
def about():
    return render_template('about.html')


@bp.route('/trr/result', methods=['POST'])
def insert():
    data = request.get_json()

    status_str = data.get("status")
    release = data.get("release")

    valid_statuses = {status.value for status in StatusEnum}


    if status_str not in valid_statuses:
        return jsonify({"error": "Invalid status value. Must be 'Aprovado', 'Reprovado', or 'Nao Testado'."}), 400
    try:
        trrresult = TRRResults(status=status_str, release=release)
        db = get_database()
        db.session.add(trrresult)
        db.session.commit()
        return jsonify({"status":"Success"}), 201

    except Exception as e:
        return __handle_error(e)



@bp.route('/trr/result', methods=['GET'])
def list():
     date_time = datetime.now(timezone.utc) - timedelta(days=1)

     query = TRRResults.query.filter(TRRResults.created_at >= date_time)
     results = query.all()

     top_last_n = int(request.args.get('top_last_n', 0))

     if top_last_n > 0:
         results = results[-top_last_n:]

     output = [TRRResults.to_dict(result) for result in results]
     return jsonify(output), 200


