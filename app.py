import pandas as pd
import plotly.express as px
import streamlit as st


DATA_FILE = "insurance_claims.csv"


@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    """Load the insurance claims dataset."""
    return pd.read_csv(file_path)


def filter_data(df: pd.DataFrame) -> pd.DataFrame:
    """Apply sidebar filters and return the filtered dataframe."""
    st.sidebar.header("Filtros")

    regions = sorted(df["region"].dropna().unique())
    policy_types = sorted(df["policy_type"].dropna().unique())
    fraud_options = sorted(df["fraud_reported"].dropna().unique())

    selected_regions = st.sidebar.multiselect(
        "Region",
        options=regions,
        default=regions,
    )
    selected_policy_types = st.sidebar.multiselect(
        "Tipo de poliza",
        options=policy_types,
        default=policy_types,
    )
    selected_fraud = st.sidebar.multiselect(
        "Reporte de fraude",
        options=fraud_options,
        default=fraud_options,
    )

    min_age = int(df["customer_age"].min())
    max_age = int(df["customer_age"].max())
    selected_age = st.sidebar.slider(
        "Edad del cliente",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age),
    )

    return df[
        (df["region"].isin(selected_regions))
        & (df["policy_type"].isin(selected_policy_types))
        & (df["fraud_reported"].isin(selected_fraud))
        & (df["customer_age"].between(selected_age[0], selected_age[1]))
    ]


def show_summary_metrics(df: pd.DataFrame) -> None:
    """Render key insurance risk metrics."""
    total_policies = len(df)
    total_claims = int(df["claim_count"].sum())
    total_claim_amount = df["claim_amount"].sum()
    total_premium = df["premium"].sum()
    loss_ratio = total_claim_amount / total_premium if total_premium else 0
    claim_frequency = total_claims / total_policies if total_policies else 0
    fraud_rate = (df["fraud_reported"].eq("Yes").mean() if total_policies else 0)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Polizas", f"{total_policies:,}")
    col2.metric("Frecuencia", f"{claim_frequency:.2f}")
    col3.metric("Ratio de perdida", f"{loss_ratio:.1%}")
    col4.metric("Fraude reportado", f"{fraud_rate:.1%}")


def show_risk_analysis(df: pd.DataFrame) -> None:
    """Render complementary risk and fraud analysis charts."""
    st.subheader("Analisis de severidad y fraude")

    severity_df = df[df["claim_count"] > 0].copy()
    if not severity_df.empty:
        severity_df["claim_severity"] = (
            severity_df["claim_amount"] / severity_df["claim_count"]
        )
        severity_chart = px.box(
            severity_df,
            x="policy_type",
            y="claim_severity",
            color="policy_type",
            title="Severidad promedio por tipo de poliza",
            labels={
                "policy_type": "Tipo de poliza",
                "claim_severity": "Severidad promedio",
            },
        )
        st.plotly_chart(severity_chart, use_container_width=True)
    else:
        st.write("No hay siniestros en la seleccion actual.")

    fraud_chart = px.bar(
        df.groupby("fraud_reported", as_index=False)["claim_amount"].sum(),
        x="fraud_reported",
        y="claim_amount",
        color="fraud_reported",
        title="Monto reclamado por indicador de fraude",
        labels={
            "fraud_reported": "Fraude reportado",
            "claim_amount": "Monto reclamado",
        },
    )
    st.plotly_chart(fraud_chart, use_container_width=True)


def main() -> None:
    """Run the Streamlit insurance risk dashboard."""
    st.set_page_config(
        page_title="Dashboard de Riesgo de Seguros",
        layout="wide",
    )

    st.title("Analisis de Riesgo Asegurador")
    st.header("Dashboard de Riesgo y Siniestros de Seguros")
    st.write(
        "Esta aplicacion permite explorar informacion historica de polizas, "
        "primas, deducibles, siniestros y reportes de fraude. Su objetivo es "
        "apoyar el analisis de frecuencia, severidad y comportamiento del "
        "riesgo para decisiones de suscripcion y gestion de reclamaciones."
    )

    df = load_data(DATA_FILE)
    filtered_df = filter_data(df)

    st.subheader("Vista previa del dataset")
    st.write(f"Cantidad de registros: {filtered_df.shape[0]}")
    st.write(f"Cantidad de columnas: {filtered_df.shape[1]}")
    st.dataframe(filtered_df.head(), use_container_width=True)

    show_summary_metrics(filtered_df)

    st.subheader("Visualizaciones obligatorias")

    if st.button("Construir histograma"):
        st.write("Histograma de distribucion del monto de siniestros.")
        histogram = px.histogram(
            filtered_df,
            x="claim_amount",
            nbins=20,
            color="fraud_reported",
            title="Distribucion de montos reclamados",
            labels={
                "claim_amount": "Monto del siniestro",
                "fraud_reported": "Fraude reportado",
            },
        )
        st.plotly_chart(histogram, use_container_width=True)

    if st.button("Construir gráfico de dispersión"):
        st.write("Relacion entre prima anual y monto reclamado.")
        scatter = px.scatter(
            filtered_df,
            x="premium",
            y="claim_amount",
            color="fraud_reported",
            size="claim_count",
            hover_data=["policy_id", "customer_age", "annual_mileage"],
            title="Prima vs monto reclamado",
            labels={
                "premium": "Prima",
                "claim_amount": "Monto reclamado",
                "fraud_reported": "Fraude reportado",
                "claim_count": "Cantidad de siniestros",
            },
        )
        st.plotly_chart(scatter, use_container_width=True)

    show_risk_analysis(filtered_df)


if __name__ == "__main__":
    main()
