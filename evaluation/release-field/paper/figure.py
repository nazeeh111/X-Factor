"""Regenerate the figure from the per-neighborhood output of reference.py."""
from collections import Counter
import json
from pathlib import Path
import sys

from reportlab.graphics import renderPDF
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib.colors import HexColor
from reportlab import rl_config


def draw(records, output):
    counts = Counter(floor for floor, _ in records["3"].values() if floor <= 1782)
    assert sum(counts.values()) == 75
    floors = sorted(counts)
    art = Drawing(430, 134)
    chart = VerticalBarChart()
    chart.x, chart.y, chart.width, chart.height = 28, 22, 388, 87
    chart.data = [tuple(counts[n] for n in floors)]
    chart.categoryAxis.categoryNames = list(map(str, floors))
    chart.categoryAxis.labels.dy = -2
    chart.valueAxis.valueMin, chart.valueAxis.valueMax, chart.valueAxis.valueStep = 0, 50, 10
    chart.valueAxis.visibleGrid = True
    chart.valueAxis.gridStrokeColor = HexColor("#d7dce0")
    chart.valueAxis.gridStrokeWidth = .5
    chart.bars[0].fillColor = HexColor("#345a6c")
    chart.bars[0].strokeWidth = 0
    chart.barWidth, chart.groupSpacing = 13, 25
    chart.barLabelFormat = "%d"
    chart.barLabels.fontSize = 9
    chart.barLabels.nudge = 3
    art.add(chart)
    art.add(String(1, 120, "Three-machine neighborhoods", fontName="Helvetica", fontSize=9))
    art.add(String(221, 0, "Lower bound from retained precedences (time units)",
                   textAnchor="middle", fontSize=9))
    rl_config.invariant = 1
    renderPDF.drawToFile(art, str(output), title="Retained bounds for the 75 surviving triples")


if __name__ == "__main__":
    draw(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]))
