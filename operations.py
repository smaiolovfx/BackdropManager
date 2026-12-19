"""Backdrop commands that operate on the current Nuke script."""

import re

import nuke

from .settings import Overrides

# Tags this plugin prepends to labels: alignment, then bold, then italic.
# The plugin never closes <b>/<i>, so a closed one belongs to the user's text.
_STYLE_TAGS = re.compile(r"^(?:<(?:left|center)>)?(?:<b>(?!.*</b>))?(?:<i>(?!.*</i>))?", re.S)


def selected_backdrops():
    """Backdrops in the current selection. The selection itself is left alone."""
    return [node for node in nuke.selectedNodes() if node.Class() == "BackdropNode"]


def label_text(label):
    """Return a backdrop label without the leading style tags we add."""
    return _STYLE_TAGS.sub("", label)


def backdrop_areas(nodes):
    """Return selected backdrop areas and their source nodes."""
    backdrop_dict = {}
    areas = []
    for node in nodes:
        if node.Class() == "BackdropNode":
            backdrop_area = int(node["bdwidth"].value() * node["bdheight"].value())
            backdrop_dict[node] = backdrop_area
            areas.append(backdrop_area)
            areas.sort()
    return areas, backdrop_dict


def snap(*args):
    """Snap the largest selected backdrop to the other selected nodes."""
    settings = Overrides()
    data = settings.restore()
    selected_nodes = nuke.selectedNodes()
    padding = data["padding"]

    if len(selected_nodes) == 0:
        return

    areas, backdrop_dict = backdrop_areas(selected_nodes)
    if areas == []:
        return

    largest = [node for node, area in backdrop_dict.items() if area == areas[-1]][0]
    selected_nodes.remove(largest)
    if not selected_nodes:
        return

    bd_x = min([node.xpos() for node in selected_nodes]) - padding
    bd_y = min([node.ypos() for node in selected_nodes]) - padding - 60
    bd_w = max([node.xpos() + node.screenWidth() for node in selected_nodes]) + padding
    bd_h = max([node.ypos() + node.screenHeight() for node in selected_nodes]) + padding

    # xpos/ypos.setValue is not undo-cached; setXYpos is. Undo step: dag.wrapped.
    largest.setXYpos(int(bd_x), int(bd_y))
    largest.knob("bdwidth").setValue(int(bd_w - bd_x))
    largest.knob("bdheight").setValue(int(bd_h - bd_y))
