import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict


class ChartGenerator:

    @staticmethod
    def create_bar_chart(df: pd.DataFrame, x_col: str, y_col: str,
                         title: str, height=600) -> go.Figure:
        fig = px.bar(
            df, x=x_col, y=y_col, title=title,
            color=y_col, color_continuous_scale='Blues',
            text=y_col if len(df) <= 20 else None
        )

        if len(df) <= 20:
            fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside')

        fig.update_layout(
            xaxis_tickangle=-45,
            height=height,
            showlegend=False,
            font=dict(size=12)
        )

        return fig

    @staticmethod
    def create_pie_chart(df: pd.DataFrame, names_col: str, values_col: str,
                         title: str) -> go.Figure:
        fig = px.pie(df, names=names_col, values=values_col, title=title)
        fig.update_traces(textposition='inside', textinfo='percent+label')
        return fig

    @staticmethod
    def create_heatmap(correlation_matrix: pd.DataFrame, title: str) -> go.Figure:
        fig = px.imshow(
            correlation_matrix,
            text_auto=True,
            title=title,
            color_continuous_scale='Blues'
        )
        return fig


class Visualizer:

    def __init__(self):
        self.chart_generator = ChartGenerator()

    def render_overview(self, df: pd.DataFrame, settings: Dict[str, str]):
        st.markdown("### 🗺️ Загальний огляд по областях")

        region_col = settings['region_col']
        value_col = settings['value_col']
        agg_func = settings['agg_func']

        overview_data = df.groupby(region_col)[value_col].agg(agg_func).reset_index()
        overview_data = overview_data.sort_values(value_col, ascending=False)

        self._render_overview_stats(overview_data, value_col)
        title = f"{agg_func.upper()} {value_col} по областях"
        fig = self.chart_generator.create_bar_chart(
            overview_data, region_col, value_col, title, height=700
        )
        st.plotly_chart(fig, use_container_width=True)

        self._render_top_regions(overview_data, region_col, value_col)

        return overview_data

    def render_drilldown(self, df: pd.DataFrame, settings: Dict[str, str]):
        st.markdown("### 🔍 Детальний аналіз області")

        region_col = settings['region_col']
        district_col = settings['district_col']
        value_col = settings['value_col']
        agg_func = settings['agg_func']

        regions = sorted(df[region_col].unique())
        selected_region = st.selectbox("Оберіть область:", regions)
        region_data = df[df[region_col] == selected_region]

        self._render_region_stats(region_data, district_col, value_col)

        district_data = region_data.groupby(district_col)[value_col].agg(agg_func).reset_index()
        district_data = district_data.sort_values(value_col, ascending=False)

        top_n = st.slider(
            f"Показати TOP районів/міст:",
            5, min(50, len(district_data)),
            min(20, len(district_data))
        )

        district_data_top = district_data.head(top_n)
        title = f"{agg_func.upper()} {value_col} - {selected_region}"
        fig = self.chart_generator.create_bar_chart(
            district_data_top, district_col, value_col, title
        )
        st.plotly_chart(fig, use_container_width=True)

        self._render_comparison(df, region_data, district_col, value_col)
        self._render_detailed_table(district_data, district_col, value_col, selected_region)

        return district_data

    def _render_overview_stats(self, data: pd.DataFrame, value_col: str):
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Областей", len(data))
        col2.metric("Максимум", f"{data[value_col].max():,.0f}")
        col3.metric("Мінімум", f"{data[value_col].min():,.0f}")
        col4.metric("Середнє", f"{data[value_col].mean():,.0f}")

    def _render_region_stats(self, data: pd.DataFrame, district_col: str, value_col: str):
        col1, col2, col3 = st.columns(3)
        col1.metric("Районів/міст", data[district_col].nunique())
        col2.metric("Загальна сума", f"{data[value_col].sum():,.0f}")
        col3.metric("Середнє", f"{data[value_col].mean():,.0f}")

    def _render_top_regions(self, data: pd.DataFrame, region_col: str, value_col: str):
        with st.expander("📊 TOP-10 областей"):
            top_10 = data.head(10).copy()
            top_10.index = range(1, len(top_10) + 1)
            top_10[value_col] = top_10[value_col].round(0).astype(int)
            st.dataframe(
                top_10[[region_col, value_col]],
                column_config={
                    region_col: "Область",
                    value_col: st.column_config.NumberColumn(
                        "Значення",
                        format="%d"
                    )
                }
            )

    def _render_comparison(self, df_all: pd.DataFrame, df_region: pd.DataFrame,
                           district_col: str, value_col: str):
        avg_ukraine = df_all.groupby(district_col)[value_col].mean().mean()
        avg_region = df_region[value_col].mean()

        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**Середнє по області**: {avg_region:,.0f}")
        with col2:
            diff = ((avg_region - avg_ukraine) / avg_ukraine * 100)
            if diff > 0:
                st.success(f"**На {diff:.1f}% вище** середнього")
            else:
                st.warning(f"**На {abs(diff):.1f}% нижче** середнього")

    def _render_detailed_table(self, data: pd.DataFrame, district_col: str,
                               value_col: str, region_name: str):
        with st.expander(f"📋 Всі райони/міста в {region_name}"):
            display_data = data.copy()
            display_data.index = range(1, len(display_data) + 1)
            display_data[value_col] = display_data[value_col].round(0).astype(int)
            st.dataframe(display_data)