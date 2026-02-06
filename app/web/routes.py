from datetime import datetime, timedelta, timezone
from models.TRRresults import TRRResults, StatusEnum
from models.ProductionResults import ProductionResults, StatusEnum
import sys
import threading
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from builder.runners.copy_files_to_client_sheets import copy_clients_sheets
import logging
from flask import (
    Blueprint,
    render_template,
    request,
    make_response,
    jsonify
    )
from database import get_database
import plotly.express as px
import plotly.io as pio
from builder.runners.copy_files_and_exe import copy_zip_files_to_official_directory

bp = Blueprint("bp", __name__)

# Configurar logging para arquivo
def setup_client_sheets_logging():
    """Configura logging específico para copy_clients_sheets em arquivo"""
    log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, 'client_sheets_updates.log')
    
    # Configurar handler para arquivo
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    
    # Formato do log
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    
    # Obter logger específico do copy_clients_sheets
    sheets_logger = logging.getLogger('builder.runners.copy_files_to_client_sheets')
    sheets_logger.addHandler(file_handler)
    sheets_logger.setLevel(logging.INFO)
    
    return log_file

def init_routes(app):
    app.register_blueprint(bp)
    # Configurar logging quando as rotas são inicializadas
    setup_client_sheets_logging()


def __handle_error(exception):
    return make_response(
        f'Error trying to handle data. Message {str(exception)}', 400
    )


@bp.route('/', methods=['GET'])
def index():

    '''Tabela refernte aos 5 dias de status de homologação'''
    trr = TRRResults.query.order_by(TRRResults.created_at.desc()).limit(5).all()
    latest_result = trr[0] if trr else None
    release_atual = latest_result.release if latest_result else "Not Available"
    created_at = latest_result.created_at.strftime('%Y-%m-%d %H:%M:%S') if latest_result else "Not Available"

    '''Filtro para adição de dashboard do ano atual.'''
    current_year = datetime.now().year
    start_of_year = datetime(current_year, 1, 1, tzinfo=timezone.utc)
    end_of_year = datetime(current_year, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
    trr_current_year = TRRResults.query.filter(
        TRRResults.created_at >= start_of_year, 
        TRRResults.created_at <= end_of_year
    ).all()

    status_counts = {"Aprovado": 0, "Reprovado": 0}
    for result in trr_current_year:
        if result.status == "Aprovado":
            status_counts["Aprovado"] += 1
        elif result.status == "Reprovado":
            status_counts["Reprovado"] += 1


    # Gerar o gráfico de pizza
    if status_counts["Aprovado"] > 0 or status_counts["Reprovado"] > 0:
        fig = px.pie(names=status_counts.keys(), values=status_counts.values(), title="")

        custom_colors = {
        "Aprovado": "#00bfae",
        "Reprovado": "#ff6347"
        }
        fig.update_traces(marker=dict(colors=[custom_colors[name] for name in status_counts.keys()]))

        fig.update_layout(
            plot_bgcolor='rgba(0, 0, 0, 0)',
            paper_bgcolor='rgba(0, 0, 0, 0)',
            height=400,
            width=600,
            title_font=dict(
                family='Arial',
                size=20,
                color='rgba(0, 191, 174, 1)'
                )
        )

        graph_html = pio.to_html(fig, full_html=False)
    else:
        graph_html = "<p>Sem dados para exibir o gráfico.</p>"


    return render_template('index.html', trr=trr, release_atual=release_atual, created_at=created_at, graph_html=graph_html)


@bp.route('/about',  methods=['GET'])
def about():
    return render_template('about.html')

@bp.route('/links',  methods=['GET'])
def links():
    return render_template('links.html')

@bp.route('/production', methods=['GET'])
def production_page():
    '''Página com os últimos 5 releases de produção'''
    production = ProductionResults.query.order_by(ProductionResults.created_at.desc()).limit(5).all()
    latest_result = production[0] if production else None
    release_atual = latest_result.release if latest_result else "Not Available"
    created_at = latest_result.created_at.strftime('%Y-%m-%d %H:%M:%S') if latest_result else "Not Available"

    '''Filtro para adição de dashboard do ano atual.'''
    current_year = datetime.now().year
    start_of_year = datetime(current_year, 1, 1, tzinfo=timezone.utc)
    end_of_year = datetime(current_year, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
    production_current_year = ProductionResults.query.filter(
        ProductionResults.created_at >= start_of_year, 
        ProductionResults.created_at <= end_of_year
    ).all()

    status_counts = {"Aprovado": 0, "Reprovado": 0}
    for result in production_current_year:
        if result.status == "Aprovado":
            status_counts["Aprovado"] += 1
        elif result.status == "Reprovado":
            status_counts["Reprovado"] += 1

    # Gerar o gráfico de pizza
    if status_counts["Aprovado"] > 0 or status_counts["Reprovado"] > 0:
        fig = px.pie(names=status_counts.keys(), values=status_counts.values(), title="")

        custom_colors = {
            "Aprovado": "#00bfae",
            "Reprovado": "#ff6347"
        }
        fig.update_traces(marker=dict(colors=[custom_colors[name] for name in status_counts.keys()]))

        fig.update_layout(
            plot_bgcolor='rgba(0, 0, 0, 0)',
            paper_bgcolor='rgba(0, 0, 0, 0)',
            height=400,
            width=600,
            title_font=dict(
                family='Arial',
                size=20,
                color='rgba(0, 191, 174, 1)'
            )
        )

        graph_html = pio.to_html(fig, full_html=False)
    else:
        graph_html = "<p>Sem dados para exibir o gráfico.</p>"

    return render_template('production_page.html', production=production, release_atual=release_atual, created_at=created_at, graph_html=graph_html)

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
        response = jsonify({"status":"Success"})
        response.status_code = 201
        # if status_str == 'Aprovado':
        #     # Função wrapper para adicionar logs específicos da API
        #     def run_copy_with_api_logs():
        #         api_logger = logging.getLogger('builder.runners.copy_files_to_client_sheets')
        #         api_logger.info(f"=== INICIANDO ATUALIZAÇÃO VIA API === Release: {release}")
        #         try:
        #             copy_clients_sheets()
        #             api_logger.info(f"=== ATUALIZAÇÃO CONCLUÍDA VIA API === Release: {release}")
        #         except Exception as e:
        #             api_logger.error(f"=== ERRO NA ATUALIZAÇÃO VIA API === Release: {release}, Erro: {e}")
            
        #     threading.Thread(target=run_copy_with_api_logs).start()
        return response

    except Exception as e:
        return __handle_error(e)



@bp.route('/trr/result', methods=['GET'])
def list():

    results = TRRResults.query.order_by(TRRResults.created_at.desc()).limit(5).all()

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
        
        response = jsonify({"status":"Success"})
        response.status_code = 201
        
        if status_str == 'Aprovado':
            def run_official_deployment():
                
                deploy_logger = logging.getLogger('builder.runners.copy_zip_files_to_official_directory')
                deploy_logger.info(f"=== INICIANDO DEPLOY OFICIAL === Release: {release}")
                try:
                    copy_zip_files_to_official_directory(release)
                    deploy_logger.info(f"=== DEPLOY OFICIAL CONCLUÍDO === Release: {release}")
                except Exception as e:
                    deploy_logger.error(f"=== ERRO NO DEPLOY OFICIAL === Release: {release}, Erro: {e}")
            
            threading.Thread(target=run_official_deployment).start()
        
        return response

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