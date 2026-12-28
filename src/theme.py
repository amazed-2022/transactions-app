#=================================================
# IMPORT
#=================================================
from dataclasses import dataclass

from config import DARK_MODE

from PySide6.QtCharts import QAbstractAxis, QChart
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication


#=================================================
# CLASSES
#=================================================
@dataclass(frozen=True)
class Theme:
    # text output
    text_background: str
    text_border: str
    text_inner_border: str

    # chart toggle buttons
    toggle_checked: str

    # table
    table_background: str
    table_grid: str
    table_selected_background: str
    table_selected_text: str
    table_header: str
    table_header_border: str
    month_colors: tuple[str, ...]
    override_highlight: str
    income: str
    expense: str

    # chart, None keeps the default grid
    chart_grid: str | None
    trendline: str


#=================================================
# THEMES
#=================================================
LIGHT = Theme(
    text_background="rgb(243, 243, 243)",
    text_border="rgba(0, 0, 0, 80)",
    text_inner_border="rgba(0, 0, 0, 40)",
    toggle_checked="rgb(220, 220, 220)",
    table_background="rgb(240, 240, 240)",
    table_grid="gray",
    table_selected_background="rgb(210, 225, 200)",
    table_selected_text="rgb(30, 28, 24)",
    table_header="rgb(220, 220, 220)",
    table_header_border="gray",
    month_colors=(
        "#F5F5F5",  # gray
        "#EBF5FF",  # blue tint
        "#EBFFEB",  # green tint
        "#FFF5EB",  # warm peach tint
    ),
    override_highlight="#FFF5DC",
    income="#008200",
    expense="#B40000",
    chart_grid=None,
    trendline="#FF7777",
)

DARK = Theme(
    text_background="rgb(37, 38, 41)",
    text_border="rgba(255, 255, 255, 60)",
    text_inner_border="rgba(255, 255, 255, 30)",
    toggle_checked="rgb(80, 84, 92)",
    table_background="rgb(37, 38, 41)",
    table_grid="rgb(70, 72, 77)",
    table_selected_background="rgb(74, 98, 66)",
    table_selected_text="rgb(240, 240, 240)",
    table_header="rgb(52, 54, 59)",
    table_header_border="rgb(80, 82, 88)",
    month_colors=(
        "#2B2C30",  # gray
        "#26303C",  # blue tint
        "#27342B",  # green tint
        "#383029",  # warm peach tint
    ),
    override_highlight="#5A4A1E",
    income="#6FCF7F",
    expense="#FF8A80",
    chart_grid="#46484D",
    trendline="#FF7777",
)


#=================================================
# THEME MANAGER
#=================================================
class ThemeManager:
    """Holds the active theme, it can be switched while the app is running."""

    def __init__(self, dark: bool):
        self.is_dark = dark

    @property
    def colors(self) -> Theme:
        return DARK if self.is_dark else LIGHT

    def apply_to_app(self, app: QApplication) -> None:
        """Set the style and colors of the standard widgets."""
        # the Windows 11 style has its own dark mode (from Qt 6.8), keep its look
        if (
            app.style().objectName().lower() == "windows11"
            and hasattr(app.styleHints(), "setColorScheme")
        ):
            scheme = Qt.ColorScheme.Dark if self.is_dark else Qt.ColorScheme.Light
            self._set_color_scheme(app, scheme)
            return

        # other styles: use Fusion in both modes, so the layout does not move
        if app.style().objectName().lower() != "fusion":
            app.setStyle("Fusion")

        if self.is_dark:
            self._set_color_scheme(app, Qt.ColorScheme.Dark)
            app.setPalette(self._dark_palette())
        else:
            self._set_color_scheme(app, Qt.ColorScheme.Light)
            # an empty palette restores the default colors
            app.setPalette(QPalette())

    def create_chart(self) -> QChart:
        """Create an empty chart with the colors of the active theme."""
        chart = QChart()

        if self.is_dark:
            # set before adding series, it would overwrite their colors
            chart.setTheme(QChart.ChartTheme.ChartThemeDark)
            chart.setBackgroundBrush(QColor(37, 38, 41))

        return chart

    def apply_to_axis(self, axis: QAbstractAxis) -> None:
        """Set the grid color, call it after the axis is added to the chart."""
        grid = self.colors.chart_grid
        if grid is not None:
            axis.setGridLineColor(QColor(grid))

    @staticmethod
    def _set_color_scheme(app: QApplication, scheme: Qt.ColorScheme) -> None:
        # colors the title bar, available from Qt 6.8
        hints = app.styleHints()
        if hasattr(hints, "setColorScheme"):
            hints.setColorScheme(scheme)

    @staticmethod
    def _dark_palette() -> QPalette:
        role = QPalette.ColorRole
        text = QColor(225, 225, 225)
        disabled_text = QColor(125, 125, 125)

        palette = QPalette(QColor(52, 54, 59), QColor(30, 31, 34))
        for text_role in (role.WindowText, role.Text, role.ButtonText, role.ToolTipText):
            palette.setColor(text_role, text)
            palette.setColor(QPalette.ColorGroup.Disabled, text_role, disabled_text)

        # lighter than the window, otherwise the empty checkboxes are not visible
        palette.setColor(role.Base, QColor(62, 64, 70))
        palette.setColor(role.AlternateBase, QColor(68, 70, 76))
        palette.setColor(role.ToolTipBase, QColor(52, 54, 59))
        palette.setColor(role.PlaceholderText, QColor(165, 165, 165))
        palette.setColor(role.Highlight, QColor(62, 104, 158))
        palette.setColor(role.HighlightedText, QColor(255, 255, 255))
        return palette


# one shared instance, config.py sets the mode used at startup
theme = ThemeManager(DARK_MODE)
