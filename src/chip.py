"""LiDAR demo.

Exercise1. Increase the number of elements of the phase array.
Exercise2. Make a PCell.
"""

from __future__ import annotations

import gdsfactory as gf
from gdsfactory.typings import Spacing


@gf.cell
def lidar(
    noutputs: int = 2**2,
    antenna_pitch: float = 2.0,
    splitter_tree_spacing: Spacing = (50.0, 70.0),
) -> gf.Component:
    """LiDAR demo PCell.

    Args:
        noutputs: number of outputs (elements of the phased array).
        antenna_pitch: pitch of the antennas.
        splitter_tree_spacing: spacing of the splitter tree.
    """
    c = gf.Component(name="lidar")

    # power splitter tree
    splitter_tree = c << gf.components.splitter_tree(
        noutputs=noutputs, spacing=splitter_tree_spacing
    )

    # phase shifters
    phase_shifter = gf.components.straight_heater_meander()
    phase_shifter_extended = gf.components.extend_ports(phase_shifter, length=20)
    phase_shifter_optical_ports: list[gf.Port] = []

    for i, port in enumerate(
        splitter_tree.ports.filter(orientation=0, port_type="optical")
    ):
        ref = c.add_ref(phase_shifter_extended, name=f"ps{i}")
        ref.mirror()
        ref.connect("o1", port)
        # expose heater electrical ports with a prefix
        c.add_ports(ref.ports.filter(port_type="electrical"), prefix=f"ps{i}")
        phase_shifter_optical_ports.append(ref.ports["o2"])

    # antennas (phased array)
    antennas = c << gf.components.array(
        gf.components.dbr(n=200),
        rows=noutputs,
        columns=1,
        column_pitch=0,
        row_pitch=antenna_pitch,
    )
    # place antennas to the right of the last phase shifter
    antennas.xmin = ref.xmax + 50
    antennas.y = 0

    ports1 = antennas.ports.filter(orientation=180)
    ports2 = phase_shifter_optical_ports

    gf.routing.route_bundle(
        c,
        ports1=ports1,
        ports2=ports2,
        radius=5,
        sort_ports=True,
        cross_section="strip",
    )

    # expose input optical port(s) of splitter tree
    c.add_ports(splitter_tree.ports.filter(port_type="optical", orientation=180))

    return c


if __name__ == "__main__":
    # Exercise 1: increase number of elements of the phase array
    # (for example: 2**6 = 64 outputs)
    c = lidar(noutputs=2**6)

    # Save GDS file
    c.write_gds("lidar.gds")

    # Optional: view the layout in klayout (if configured)
    c.show()
