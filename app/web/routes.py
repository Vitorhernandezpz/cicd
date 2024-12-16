from flask import (
    Blueprint,
    render_template,
    request,
    make_response,
    jsonify
    )
from datetime import datetime, timedelta, timezone
from models.TRRresults import TRRResults, StatusEnum
from models.ProductionResults import ProductionResults, StatusEnum
from database import get_database
import os

bp = Blueprint("bp", __name__)


def init_routes(app):
    app.register_blueprint(bp)


def __handle_error(exception):
    return make_response(
        f'Error trying to handle data. Message {str(exception)}', 400
    )


@bp.route('/', methods=['GET'])
def index():

    five_days_ago = datetime.now(timezone.utc) - timedelta(days=5)

    # TESTE DASHBOARD
    trr = TRRResults.query.filter(TRRResults.created_at >= five_days_ago).order_by(TRRResults.created_at.desc()).all()


    latest_result = trr[0] if trr else None
    release_atual = latest_result.release if latest_result else "Not Available"
    created_at = latest_result.created_at.strftime('%Y-%m-%d %H:%M:%S') if latest_result else "Not Available"

    return render_template('index.html', trr=trr, release_atual=release_atual, created_at=created_at)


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

    five_days_ago = datetime.now(timezone.utc) - timedelta(days=5)

    query = TRRResults.query.filter(TRRResults.created_at >= five_days_ago).order_by(TRRResults.created_at.desc())
    results = query.all()


    top_last_n = int(request.args.get('top_last_n', 0))
    if top_last_n > 0:
        results = results[-top_last_n:]

    output = [TRRResults.to_dict(result) for result in results]
    return jsonify(output), 200


@bp.route('/trr/production', methods=['POST'])
def insert_prod():
    data = request.get_json()

    status_str = data.get("status")
    release = data.get("release")

    valid_statuses = {status.value for status in StatusEnum}


    if status_str not in valid_statuses:
        return jsonify({"error": "Invalid status value. Must be 'Aprovado', 'Reprovado', or 'Nao Testado'."}), 400
    try:
        prodresult = ProductionResults(status=status_str, release=release)
        db = get_database()
        db.session.add(prodresult)
        db.session.commit()
        return jsonify({"status":"Success"}), 201

    except Exception as e:
        return __handle_error(e)



@bp.route('/trr/production', methods=['GET'])
def list_prod():

    five_days_ago = datetime.now(timezone.utc) - timedelta(days=5)

    query = ProductionResults.query.filter(ProductionResults.created_at >= five_days_ago).order_by(ProductionResults.created_at.desc())
    results = query.all()


    top_last_n = int(request.args.get('top_last_n', 0))
    if top_last_n > 0:
        results = results[-top_last_n:]

    output = [ProductionResults.to_dict(result) for result in results]
    return jsonify(output), 200



@bp.route('/hotfix', methods=['GET'])
def hotfix_page():
    log_file_path = 'C:/devops/ci-cd/app/miscelaneous/hotfixes/logs.txt'
    if not os.path.exists(log_file_path):
        logs = None
    else:
        try:
            with open(log_file_path, 'r', encoding='utf-8') as log_file:
                logs = log_file.readlines()
                logs = logs[-10:] if logs else ["No logs available"]
        except Exception as e:
            logs = None

    return render_template('hotfix_page.html', logs=logs)