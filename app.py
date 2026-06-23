import pandas as pd
import plotly.express as px
import streamlit as st


DATA_FILE = "insurance_claims.csv"
RISK_LABELS = {
    "policy_id": "Poliza",
    "customer_age": "Edad del cliente",
    "gender": "Genero",
    "region": "Region",
    "policy_type": "Tipo de poliza",
    "premium": "Prima",
    "deductible": "Deducible",
    "vehicle_age": "Edad del vehiculo",
    "annual_mileage": "Kilometraje anual",
    "claim_count": "Numero de siniestros",
    "claim_amount": "Monto reclamado",
    "fraud_reported": "Fraude reportado",
    "loss_ratio": "Ratio de perdida",
    "claim_severity": "Severidad",
    "risk_score": "Score de riesgo",
}


@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    """Load and enrich the insurance claims dataset."""
    df = pd.read_csv(file_path)
    return add_risk_features(df)


def add_risk_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create business indicators used by the dashboard."""
    enriched_df = df.copy()
    enriched_df["loss_ratio"] = (
        enriched_df["claim_amount"] / enriched_df["premium"]
    ).round(2)
    enriched_df["claim_severity"] = (
        enriched_df["claim_amount"] / enriched_df["claim_count"].replace(0, pd.NA)
    ).fillna(0)
    enriched_df["risk_score"] = (
        enriched_df["loss_ratio"] * 35
        + enriched_df["claim_count"] * 12
        + enriched_df["fraud_reported"].eq("Yes") * 30
        + (enriched_df["annual_mileage"] > 20000) * 8
    ).round(1)
    return enriched_df


def format_currency(value: float) -> str:
    """Format numeric values as currency-like amounts."""
    return f"${value:,.0f}"


def format_percent(value: float) -> str:
    """Format decimal values as percentages."""
    return f"{value:.1%}"


def configure_page() -> None:
    """Set page configuration and dashboard styling."""
    st.set_page_config(
        page_title="Dashboard de Riesgo de Seguros",
        layout="wide",
    )
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.6rem;
            font-weight: 700;
        }
        [data-testid="stMetricLabel"] {
            color: #475569;
            font-size: 0.9rem;
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid #e2e8f0;
            border-radius: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def filter_data(df: pd.DataFrame) -> pd.DataFrame:
    """Apply sidebar filters and return the filtered dataframe."""
    st.sidebar.header("Filtros de cartera")

    selected_regions = st.sidebar.multiselect(
        "Region",
        options=sorted(df["region"].dropna().unique()),
        default=sorted(df["region"].dropna().unique()),
    )
    selected_policy_types = st.sidebar.multiselect(
        "Tipo de poliza",
        options=sorted(df["policy_type"].dropna().unique()),
        default=sorted(df["policy_type"].dropna().unique()),
    )
    selected_fraud = st.sidebar.multiselect(
        "Fraude reportado",
        options=sorted(df["fraud_reported"].dropna().unique()),
        default=sorted(df["fraud_reported"].dropna().unique()),
    )

    min_age = int(df["customer_age"].min())
    max_age = int(df["customer_age"].max())
    selected_age = st.sidebar.slider(
        "Edad del cliente",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age),
    )

    max_loss_ratio = float(df["loss_ratio"].max())
    selected_loss_ratio = st.sidebar.slider(
        "Ratio de perdida maximo",
        min_value=0.0,
        max_value=max_loss_ratio,
        value=max_loss_ratio,
        step=0.1,
    )

    return df[
        (df["region"].isin(selected_regions))
        & (df["policy_type"].isin(selected_policy_types))
        & (df["fraud_reported"].isin(selected_fraud))
        & (df["customer_age"].between(selected_age[0], selected_age[1]))
        & (df["loss_ratio"] <= selected_loss_ratio)
    ]


def show_header() -> None:
    """Render dashboard title and business context."""
    st.title("Analisis de Riesgo Asegurador")
    st.header("Dashboard de Riesgo y Siniestros de Seguros")
    st.write(
        "Herramienta exploratoria para monitorear polizas, primas, "
        "siniestros y posibles alertas de fraude. El enfoque esta en "
        "frecuencia, severidad, rentabilidad tecnica y concentracion "
        "del riesgo."
    )


def show_summary_metrics(df: pd.DataFrame) -> None:
    """Render key insurance risk metrics."""
    total_policies = len(df)
    total_claims = int(df["claim_count"].sum())
    total_premium = df["premium"].sum()
    total_claim_amount = df["claim_amount"].sum()
    claim_frequency = total_claims / total_policies if total_policies else 0
    loss_ratio = total_claim_amount / total_premium if total_premium else 0
    fraud_rate = df["fraud_reported"].eq("Yes").mean() if total_policies else 0
    avg_severity = (
        df.loc[df["claim_count"] > 0, "claim_severity"].mean()
        if total_claims
        else 0
    )

    metric_cols = st.columns(6)
    metric_cols[0].metric("Polizas", f"{total_policies:,}")
    metric_cols[1].metric("Prima total", format_currency(total_premium))
    metric_cols[2].metric("Siniestros", f"{total_claims:,}")
    metric_cols[3].metric("Frecuencia", format_percent(claim_frequency))
    metric_cols[4].metric("Ratio perdida", format_percent(loss_ratio))
    metric_cols[5].metric("Severidad prom.", format_currency(avg_severity))

    st.caption(f"Fraude reportado en la seleccion: {format_percent(fraud_rate)}")


def show_portfolio_overview(df: pd.DataFrame) -> None:
    """Render portfolio charts by region and policy type."""
    col1, col2 = st.columns(2)

    premium_by_region = (
        df.groupby("region", as_index=False)
        .agg(premium=("premium", "sum"), claim_amount=("claim_amount", "sum"))
        .sort_values("premium", ascending=False)
    )
    premium_chart = px.bar(
        premium_by_region,
        x="region",
        y=["premium", "claim_amount"],
        barmode="group",
        title="Prima emitida vs monto reclamado por region",
        labels=RISK_LABELS,
        color_discrete_sequence=["#2563eb", "#dc2626"],
    )
    col1.plotly_chart(premium_chart, use_container_width=True)

    policy_mix = (
        df.groupby("policy_type", as_index=False)
        .agg(
            policies=("policy_id", "count"),
            claim_amount=("claim_amount", "sum"),
        )
        .sort_values("policies", ascending=False)
    )
    mix_chart = px.treemap(
        policy_mix,
        path=["policy_type"],
        values="policies",
        color="claim_amount",
        color_continuous_scale="Blues",
        title="Composicion de cartera por tipo de poliza",
        labels=RISK_LABELS,
    )
    col2.plotly_chart(mix_chart, use_container_width=True)


def show_claims_and_severity(df: pd.DataFrame) -> None:
    """Render claims frequency and severity analysis."""
    severity_df = df[df["claim_count"] > 0].copy()

    col1, col2 = st.columns(2)
    frequency_chart = px.histogram(
        df,
        x="claim_count",
        color="policy_type",
        title="Distribucion de frecuencia de siniestros",
        labels=RISK_LABELS,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    col1.plotly_chart(frequency_chart, use_container_width=True)

    if severity_df.empty:
        col2.write("No hay siniestros en la seleccion actual.")
    else:
        severity_chart = px.box(
            severity_df,
            x="policy_type",
            y="claim_severity",
            color="policy_type",
            title="Severidad por tipo de poliza",
            labels=RISK_LABELS,
            color_discrete_sequence=px.colors.qualitative.Safe,
        )
        col2.plotly_chart(severity_chart, use_container_width=True)

    scatter = px.scatter(
        df,
        x="annual_mileage",
        y="claim_amount",
        color="fraud_reported",
        size="claim_count",
        hover_data=["policy_id", "policy_type", "premium", "loss_ratio"],
        title="Exposicion: kilometraje anual vs monto reclamado",
        labels=RISK_LABELS,
        color_discrete_map={"No": "#2563eb", "Yes": "#dc2626"},
    )
    st.plotly_chart(scatter, use_container_width=True)


def show_fraud_analysis(df: pd.DataFrame) -> None:
    """Render fraud monitoring visuals and high-risk records."""
    col1, col2 = st.columns(2)

    fraud_amount = (
        df.groupby("fraud_reported", as_index=False)
        .agg(
            policies=("policy_id", "count"),
            claim_amount=("claim_amount", "sum"),
        )
        .sort_values("claim_amount", ascending=False)
    )
    fraud_chart = px.bar(
        fraud_amount,
        x="fraud_reported",
        y="claim_amount",
        color="fraud_reported",
        title="Monto reclamado por indicador de fraude",
        labels=RISK_LABELS,
        color_discrete_map={"No": "#2563eb", "Yes": "#dc2626"},
    )
    col1.plotly_chart(fraud_chart, use_container_width=True)

    risk_chart = px.scatter(
        df,
        x="loss_ratio",
        y="risk_score",
        color="fraud_reported",
        size="claim_amount",
        hover_data=["policy_id", "region", "policy_type", "claim_count"],
        title="Mapa de alertas: ratio de perdida vs score de riesgo",
        labels=RISK_LABELS,
        color_discrete_map={"No": "#2563eb", "Yes": "#dc2626"},
    )
    col2.plotly_chart(risk_chart, use_container_width=True)

    st.subheader("Top polizas para revision")
    top_risk = (
        df.sort_values(["risk_score", "claim_amount"], ascending=False)
        .head(10)
        .loc[
            :,
            [
                "policy_id",
                "region",
                "policy_type",
                "premium",
                "claim_count",
                "claim_amount",
                "loss_ratio",
                "fraud_reported",
                "risk_score",
            ],
        ]
    )
    display_top_risk = top_risk.copy()
    display_top_risk["premium"] = display_top_risk["premium"].map(format_currency)
    display_top_risk["claim_amount"] = display_top_risk["claim_amount"].map(
        format_currency
    )
    display_top_risk["loss_ratio"] = display_top_risk["loss_ratio"].map("{:.2f}".format)
    display_top_risk["risk_score"] = display_top_risk["risk_score"].map("{:.1f}".format)

    st.dataframe(display_top_risk, use_container_width=True, hide_index=True)


def show_required_visualizations(df: pd.DataFrame) -> None:
    """Keep the required Streamlit buttons from the project brief."""
    st.subheader("Visualizaciones obligatorias del proyecto")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Construir histograma"):
            st.write("Histograma de distribucion del monto de siniestros.")
            histogram = px.histogram(
                df,
                x="claim_amount",
                nbins=20,
                color="fraud_reported",
                title="Distribucion de montos reclamados",
                labels=RISK_LABELS,
                color_discrete_map={"No": "#2563eb", "Yes": "#dc2626"},
            )
            st.plotly_chart(histogram, use_container_width=True)

    with col2:
        if st.button("Construir gráfico de dispersión"):
            st.write("Relacion entre prima anual y monto reclamado.")
            scatter = px.scatter(
                df,
                x="premium",
                y="claim_amount",
                color="fraud_reported",
                size="claim_count",
                hover_data=["policy_id", "customer_age", "annual_mileage"],
                title="Prima vs monto reclamado",
                labels=RISK_LABELS,
                color_discrete_map={"No": "#2563eb", "Yes": "#dc2626"},
            )
            st.plotly_chart(scatter, use_container_width=True)


def show_dataset_preview(df: pd.DataFrame) -> None:
    """Render dataset dimensions and sample rows."""
    st.subheader("Vista previa del dataset")
    col1, col2 = st.columns(2)
    col1.write(f"Cantidad de registros: {df.shape[0]}")
    col2.write(f"Cantidad de columnas: {df.shape[1]}")
    st.dataframe(df.head(12), use_container_width=True, hide_index=True)


def main() -> None:
    """Run the Streamlit insurance risk dashboard."""
    configure_page()
    show_header()

    df = load_data(DATA_FILE)
    filtered_df = filter_data(df)

    if filtered_df.empty:
        st.warning("No hay datos para la combinacion de filtros seleccionada.")
        return

    show_summary_metrics(filtered_df)

    tab_overview, tab_claims, tab_fraud, tab_data = st.tabs(
        [
            "Cartera",
            "Siniestros y severidad",
            "Fraude y alertas",
            "Datos",
        ]
    )

    with tab_overview:
        show_portfolio_overview(filtered_df)

    with tab_claims:
        show_claims_and_severity(filtered_df)
        show_required_visualizations(filtered_df)

    with tab_fraud:
        show_fraud_analysis(filtered_df)

    with tab_data:
        show_dataset_preview(filtered_df)


if __name__ == "__main__":
    main()
