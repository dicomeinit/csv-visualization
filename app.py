import os
import streamlit as st

from src.utils import DataFrameValidator, ColumnDetector, DataAggregator
from src.data_loader import DataLoader
from src.visualizer import Visualizer

st.set_page_config(
    page_title="📊 CSV Data Visualization Tool",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

class CSVVisualizationApp:
    def __init__(self):
        self.data_loader = DataLoader()
        self.validator = DataFrameValidator()
        self.column_detector = ColumnDetector()
        self.visualizer = Visualizer()
        self.df = None

    def render_header(self):
        st.markdown(
            '<h1 style="text-align: center;">📊 CSV Data Visualization Tool</h1>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<p style="text-align: center; color: #666;">Аналіз регіональних даних України</p>',
            unsafe_allow_html=True
        )

    def render_sidebar(self):
        with st.sidebar:
            st.header("⚙️ Налаштування")
            
            show_both = st.checkbox("Показати обидва режими", False)
            show_stats = st.checkbox("Показати статистику", True)

            return {
                'show_both': show_both,
                'show_stats': show_stats
            }

    def load_data(self):
        if os.path.exists("data/input_data.csv"):
            try:
                self.df = self.data_loader.load_local_csv("data/input_data.csv")
                st.success("✅ Автоматично завантажено `data/input_data.csv`")
                st.info("💡 Ви можете завантажити інші дані нижче, щоб замінити поточні")
            except Exception as e:
                st.warning(f"Автозавантаження не вдалось: {e}")

        st.subheader("📊 Завантаження даних")
        tab1, tab2 = st.tabs(["🔗 URL", "📁 Файл"])

        with tab1:
            self.load_from_url()

        with tab2:
            self.load_from_file()

    def load_from_url(self):
        url = st.text_input(
            "Google Drive URL або прямий URL до CSV",
            placeholder="https://drive.google.com/file/d/..."
        )

        if url and st.button("Завантажити з URL"):
            try:
                with st.spinner("Завантажую дані..."):
                    self.df = self.data_loader.load_from_url(url)
                st.success("✅ Дані успішно завантажено!")
            except Exception as e:
                st.error(f"Помилка завантаження: {e}")

    def load_from_file(self):
        uploaded = st.file_uploader("Виберіть CSV файл", type=['csv'])

        if uploaded:
            try:
                self.df = self.data_loader.load_from_file(uploaded)
                st.success("✅ Файл успішно завантажено!")
            except Exception as e:
                st.error(f"Помилка завантаження: {e}")

    def validate_and_show_stats(self, show_stats=True):
        try:
            report = self.validator.get_validation_report(self.df)

            if not report['is_valid']:
                st.error(f"Помилка валідації: {', '.join(report['errors'])}")
                return False

            if report['warnings'] and show_stats:
                with st.expander("⚠️ Попередження", expanded=False):
                    for warning in report['warnings']:
                        st.warning(warning)

            if show_stats:
                st.subheader("📊 Статистика даних")
                info = report['info']

                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Рядків", f"{info['rows']:,}")
                col2.metric("Колонок", info['columns'])
                col3.metric("Пам'ять (MB)", f"{info['memory_usage_mb']:.2f}")
                col4.metric("Унікальність",
                            f"{(len(self.df.drop_duplicates()) / len(self.df) * 100):.1f}%")

            return True

        except Exception as e:
            st.error(f"Помилка валідації: {e}")
            return False

    def render_column_settings(self):
        st.subheader("⚙️ Налаштування колонок")

        suggestions = self.column_detector.suggest_columns(self.df)

        col1, col2, col3 = st.columns(3)

        with col1:
            region_col = st.selectbox(
                "🏛️ Область",
                self.df.columns,
                index=0 if not suggestions['region'] else list(self.df.columns).index(suggestions['region'])
            )

        with col2:
            district_col = st.selectbox(
                "📍 Район/Місто",
                self.df.columns,
                index=0 if not suggestions['district'] else list(self.df.columns).index(suggestions['district'])
            )

        with col3:
            numeric_cols = self.df.select_dtypes(include=['number']).columns
            value_col = st.selectbox(
                "📈 Значення",
                numeric_cols,
                index=0
            )

        agg_func = st.selectbox(
            "📊 Метод агрегації",
            list(DataAggregator.AggregationType),
            format_func=lambda x: x.display_name
        )

        return {
            'region_col': region_col,
            'district_col': district_col,
            'value_col': value_col,
            'agg_func': agg_func.func_name
        }

    def render_visualization(self, settings, sidebar_config):
        if sidebar_config['show_both']:
            self.visualizer.render_overview(self.df, settings)

            st.divider()

            self.visualizer.render_drilldown(self.df, settings)
        else:
            mode = st.radio(
                "🎯 Режим візуалізації",
                ["overview", "drilldown"],
                format_func=lambda x: {
                    'overview': '🗺️ Огляд всіх областей',
                    'drilldown': '🔍 Детальний аналіз області'
                }[x],
                horizontal=True
            )

            if st.button("🎨 Створити візуалізацію", type="primary"):
                if mode == 'overview':
                    self.visualizer.render_overview(self.df, settings)
                else:
                    self.visualizer.render_drilldown(self.df, settings)

    def run(self):
        self.render_header()
        sidebar_config = self.render_sidebar()

        self.load_data()

        if self.df is not None:
            if not self.validate_and_show_stats(sidebar_config['show_stats']):
                st.stop()

            with st.expander(" Переглянути дані"):
                rows = st.slider("Рядків", 5, 100, 10)
                st.dataframe(self.df.head(rows))

            settings = self.render_column_settings()
            st.divider()

            self.render_visualization(settings, sidebar_config)

def main():
    app = CSVVisualizationApp()
    app.run()


if __name__ == "__main__":
    main()