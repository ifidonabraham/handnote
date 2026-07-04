from kivy.uix.widget import Widget
from kivy.properties import ListProperty, NumericProperty
from kivy.graphics import Color, Line

class RuledPage(Widget):
    line_color = ListProperty([0.3, 0.3, 0.3, 0.2])
    page_color = ListProperty([1, 1, 0.95, 1])  # background (off-white by default)
    margin = NumericProperty(12)
    line_gap = NumericProperty(28)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.strokes = []  # list of lists of points
        with self.canvas:
            Color(*self.page_color)
            self._bg_rect = None
        self.bind(size=self.redraw_lines, pos=self.redraw_lines)
        self.redraw_lines()

    def redraw_lines(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(*self.page_color)
            from kivy.graphics import Rectangle
            Rectangle(pos=self.pos, size=self.size)
            Color(*self.line_color)
            y = self.top - self.line_gap - self.margin
            left = self.x + self.margin
            right = self.right - self.margin
            while y > self.y + self.margin:
                Line(points=[left, y, right, y], width=1)
                y -= self.line_gap