from datetime import datetime
from models.TRRresults import TRRResults
from sqlalchemy import extract
import plotly.express as px
import plotly.io as pio


def create_dashboard():

    start_of_2025 = datetime(2025, 1, 1)
    end_of_2025 = datetime(2025, 12, 31, 23, 59, 59)
    trr_2025 = TRRResults.query.filter(TRRResults.created_at >= start_of_2025, TRRResults.created_at <= end_of_2025).all()

    status_counts = {"Aprovado": 0, "Reprovado": 0}
    for result in trr_2025:
        if result.status == "Aprovado":
            status_counts["Aprovado"] += 1
        elif result.status == "Reprovado":
            status_counts["Reprovado"] += 1

    
    # Gerar o gráfico de pizza
    if status_counts["Aprovado"] > 0 or status_counts["Reprovado"] > 0:
        fig = px.pie(names=status_counts.keys(), values=status_counts.values(), title="Resultados Homologação 2025")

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