Combining Elements and Cells
============================

A metal mark may consist of several rectangular elements. Each rectangle
has a ``shape`` that defines its outline and a ``layer`` that specifies
where it is drawn. Group the rectangles to move the mark as a unit.

For a splitter, you can place three MMIs and their connecting waveguides
in one cell and choose which ports to expose to the next circuit.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Task
     - Interface
   * - Move elements on the same layer together.
     - ``fp.el.Group``
   * - Combine elements across layers or label a device instance.
     - ``fp.Composite``
   * - Define a reusable unit with its own external ports.
     - ``fp.Device``
   * - Add elements to a device and keep its existing ports.
     - ``device.with_patches()``
   * - Export several cells in one GDS file.
     - ``fp.Library``

Each example defines a PCell. Inside ``build()``, add instances to
``insts``, elements to ``elems`` and the terminals you want to expose
to ``ports``. Instantiate the PCell after the class definition to
preview or export it.

Run each complete example as a separate script in a PhotoCAD project
with the GPDK. The scripts save GDS files in the adjacent ``local`` folder.
The arrows, dimensions and explanatory captions appear only in this guide.

Group
-----

``fp.el.Group(*primitives)`` groups elements on the **same layer**.
Pass the elements individually or unpack a list with ``*``. Set
``origin=(x, y)`` to offset the group from its local origin.
For elements on different layers, use ``fp.Composite``.

.. _grouping-shapes:

Grouping Elements
~~~~~~~~~~~~~~~~~

In ``AlignmentMarks``, add each group to ``elems`` inside ``build()`` to
place all four marks in one PCell.

Two overlapping bars form the corner of an alignment mark.
``appended(tip)`` returns a new group with a third bar, leaving the
original corner available for comparison. Rotate the completed mark
about the origin before moving it into the row.

.. image:: image/assembly_marks.png
   :width: 660px
   :align: center
   :alt: Add the highlighted bar to the M1 corner, then rotate the mark or copy it to M2.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk.technology import get_technology

    TECH = get_technology()
    L = TECH.LAYER


    class AlignmentMarks(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            # Start with an L and add a short bar at its open end.
            bars = [
                fp.el.Rect(width=2, height=12, center=(-5, 0), layer=L.M1_DRW),
                fp.el.Rect(width=12, height=2, center=(0, -5), layer=L.M1_DRW),
            ]
            corner = fp.el.Group(*bars)
            tip = fp.el.Rect(width=2, height=5, center=(5, -3.5), layer=L.M1_DRW)
            mark = corner.appended(tip)
            turned = mark.rotated(degrees=90).translated(36, 0)

            elems += corner
            elems += mark.translated(18, 0)
            elems += turned
            elems += mark.with_layer(L.M2_DRW).translated(54, 0)
            return insts, elems, ports


    result = AlignmentMarks()
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

From left to right, the first two marks show the effect of ``appended()``.
The third is the same mark rotated by 90 degrees. On the right,
``with_layer()`` moves all three bars to M2 in the new copy.
The outlines at the overlaps are still visible because grouping keeps
the individual rectangles. To merge their outlines, see :doc:`boolean_operations`.

Grouping Boolean Results
~~~~~~~~~~~~~~~~~~~~~~~~

In ``SplitPlate``, subtracting the slot from the plate leaves two pieces
separated by ``slot_width``. Pass the resulting ``PolygonSet`` to
``fp.el.Group()`` to rotate both pieces about the same point in one call.

.. image:: image/assembly_cut.png
   :width: 660px
   :align: center
   :alt: Subtract the dashed slot and rotate both pieces by 90 degrees, keeping the 4 µm gap.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk.technology import get_technology

    TECH = get_technology()
    L = TECH.LAYER


    class SplitPlate(fp.PCell):
        slot_width: float = fp.PositiveFloatParam()

        def build(self):
            insts, elems, ports = super().build()
            plate = fp.el.Rect(width=16, height=12, center=(0, 0), layer=L.M1_DRW)
            slot = fp.el.Rect(width=self.slot_width, height=16, center=(0, 0), layer=L.M1_DRW)
            pieces = plate - slot
            pair = fp.el.Group(pieces)

            elems += plate
            elems += pair.translated(22, 0)
            elems += pair.rotated(degrees=90).translated(44, 0)
            return insts, elems, ports


    result = SplitPlate(slot_width=4)
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

The dashed rectangle marks the area removed from the plate. The two
pieces rotate together, keeping the 4 µm gap between them.

Composite
---------

``fp.Composite(*elements)`` can combine elements on different layers
with device instances. Transform the composite to move all its parts
together. Each element stays on its original layer.

.. _combining-multiple-layers:

Combining Elements Across Layers
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A pad uses a 16 µm square on M1, a 12 µm square on M2 and a 5 × 5 array
of vias. ``reposition_origin=fp.Alignment.MIDDLE_CENTER`` centers the
array at the origin shared by the two squares.

.. image:: image/assembly_pad.png
   :width: 660px
   :align: center
   :alt: The M1 square, M2 square and VIA1 array shown separately and then centered together.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk.technology import get_technology

    TECH = get_technology()
    L = TECH.LAYER


    class PadLayers(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            bottom = fp.el.Rect(width=16, height=16, center=(0, 0), layer=L.M1_DRW)
            top = fp.el.Rect(width=12, height=12, center=(0, 0), layer=L.M2_DRW)
            via = fp.el.Rect(width=1, height=1, center=(0, 0), layer=L.VIA1_DRW)
            cuts = via.new_array(
                cols=5, rows=5, col_width=2, row_height=2,
                reposition_origin=fp.Alignment.MIDDLE_CENTER,
            )
            pad = fp.Composite(bottom, top, cuts)

            # Show the two squares and the via array before the complete pad.
            elems += bottom
            elems += top.translated(20, 0)
            elems += cuts.translated(40, 0)
            elems += pad.translated(60, 0)
            return insts, elems, ports


    result = PadLayers()
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

The first three positions show the M1 square, the M2 square and the via
array separately. The call to ``pad.translated(60, 0)`` moves all three
elements together to the last position.
When running the script, toggle M1 and M2 in the Layout View to inspect the via array.

.. _combining-shapes-and-devices:

Combining Elements with a Device
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Start with an MMI instance from ``pdk.Mmi1x2()`` and add a frame and a label.
For the frame, extend the MMI's :doc:`bounding_box` by 2 µm on each side
and subtract a copy inset by 0.4 µm. This leaves a thin border on M1.
Create the letters “MMI” separately with ``fp.el.Label`` on ``TEXT_NOTE``.

.. image:: image/assembly_parts.png
   :width: 660px
   :align: center
   :alt: The MMI, a hollow M1 frame and a text label shown separately.

``MarkedMmi(parts_only=True)`` places the three parts side by side for
inspection. By default, ``MarkedMmi`` centers the frame on the MMI
and places the label above it. The second view shows the resulting
``fp.Composite`` on the left and a copy shifted 60 µm to the right.

.. image:: image/assembly_frame.png
   :width: 660px
   :align: center
   :alt: Two identical framed and labeled MMIs with a 60 µm horizontal offset.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk import all as pdk
    from gpdk.technology import get_technology
    from gpdk.technology.fonts.font_std_vented import FONT

    TECH = get_technology()
    L = TECH.LAYER


    class MarkedMmi(fp.PCell):
        parts_only: bool = fp.BooleanParam(default=False)

        def build(self):
            insts, elems, ports = super().build()
            # Build the MMI and use its bounds to size the frame.
            mmi = pdk.Mmi1x2()
            (x0, y0), (x1, y1) = fp.get_bounding_box(mmi)
            box = fp.el.Rect(
                width=x1 - x0 + 4, height=y1 - y0 + 4,
                center=((x0 + x1) / 2, (y0 + y1) / 2), layer=L.M1_DRW,
            )
            inset = box.buffered(-0.4)
            frame = fp.el.Group(box - inset)
            label = fp.el.Label(content="MMI", font=FONT, font_size=3, layer=L.TEXT_NOTE)

            if self.parts_only:
                insts += mmi
                elems += frame.translated(50, 0)
                elems += label.translated(99, -1.5)
            else:
                tagged = fp.Composite(mmi, frame, label.translated(12, 10))
                copy = tagged.translated(60, 0)
                elems += tagged
                elems += copy
            return insts, elems, ports


    # Show the parts separately, then export the assembled pair.
    parts = MarkedMmi(parts_only=True)
    fp.plot(parts)

    result = MarkedMmi(name="tagged_mmi")
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

A composite has no external port list. To create a cell with the
original MMI ports, insert the following line just after ``tagged``
is defined in ``build()``. At that point, the MMI and its ports share
the same local origin.

.. code-block:: python

    cell = tagged.with_ports(*mmi.ports).with_name("marked_mmi")

``cell`` is a cell definition. Use ``fp.place()`` to place it by a port.

.. note::

   Both ``fp.Composite`` and ``fp.Device`` can move the MMI, frame and label
   together. Use ``fp.Composite`` to keep them in the current cell without
   adding a new level to the GDS hierarchy. If you want to reuse the
   assembly as a separate cell, go straight to ``fp.Device`` and pass
   ``ports=mmi.ports`` to expose the original MMI ports.

Device
------

``fp.Device`` creates a reference to a cell. The cell defines the contents
and external ports. Each reference places that cell in a layout.

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Parameter
     - Description
   * - ``name``
     - Name of the cell. Choose a name you can recognize in the GDS hierarchy.
   * - ``content``
     - Elements, placed instances and routes that make up the cell.
   * - ``ports``
     - Terminals to expose on the device. Omitting this argument leaves
       the device with no external ports, even when its children have ports.
   * - ``transform``
     - Transformation applied to the reference, including its ports.
   * - ``properties``
     - Optional properties attached to the reference.

Creating a Device
~~~~~~~~~~~~~~~~~

The three views below come from the same ``Splitter`` PCell. Each shows
one stage of ``Splitter.build()``. To run all three, see the
:ref:`complete 1 × 4 splitter example <device-splitter-complete>`.

In ``Splitter(stage=1)``, a 1 × 2 MMI has an 8 µm extension on each arm.
Pass the MMI and its three extensions to ``fp.Device`` as ``content``,
then add the resulting instance to ``insts``.

.. code-block:: python

    parts = [mmi, feed, lower, upper]

    if self.stage == 1:
        bare = fp.Device(name="extensions", content=parts)
        insts += bare
        ports += bare.ports

.. image:: image/assembly_bare.png
   :width: 660px
   :align: center
   :alt: An MMI with one input extension and two output extensions, without external port labels.

The three extensions still have ports, but ``bare`` exposes none of them.
Without a ``ports`` argument, ``bare.ports`` is empty, so the script prints ``0``.

Exposing Ports
~~~~~~~~~~~~~~

``Splitter(stage=2)`` keeps the same ``parts`` and exposes the three free
ends. The input extension connects to the MMI at ``feed["op_1"]``, so
its free end is ``op_0``. Each output extension has a free ``op_1``.

.. code-block:: python

    unit = fp.Device(
        name="extended_mmi", content=parts,
        ports=[
            feed["op_0"].with_name("in"),
            lower["op_1"].with_name("lo"),
            upper["op_1"].with_name("hi"),
        ],
    )
    insts += unit
    if self.stage == 2:
        ports += unit.ports

.. image:: image/assembly_unit.png
   :width: 660px
   :align: center
   :alt: The same MMI with in at the left, hi at the upper right and lo at the lower right.

``ports += unit.ports`` exposes all three ports on the PCell.
``unit["in"]`` is at x = −8 µm. Both outputs are at x = 43 µm,
with ``unit["lo"]`` at y = −2.5 µm and ``unit["hi"]`` at y = 2.5 µm.
The three junctions at the MMI are internal to the device.
See :doc:`port_operations` for more ways to select and rename ports.

Reusing a Device
~~~~~~~~~~~~~~~~

At the default ``stage=3``, place two more instances of ``unit`` by their
``in`` ports. Connect ``lo`` to the lower instance and ``hi`` to the upper
instance, then add both instances and their routes to ``insts``.

.. code-block:: python

    bottom = fp.place(unit, "in", at=(90, -22))
    top = fp.place(unit, "in", at=(90, 22))
    links = fp.create_links(specs=[
        fp.LinkBetween(unit["lo"], bottom["in"]),
        fp.LinkBetween(unit["hi"], top["in"]),
    ])
    insts += bottom, top
    insts += links

.. image:: image/assembly_splitter.png
   :width: 660px
   :align: center
   :alt: A 1 × 4 splitter with the lower two outputs numbered 1 and 2 and the upper outputs numbered 3 and 4.

Add only the input and the four free outputs to ``ports``, numbering
the outputs from bottom to top. The final preview hides the cladding
to show the routes. The GDS keeps the cladding and uses
``max_port_depth=1`` to show port markers only at the parent level.

.. _device-splitter-complete:

**Complete 1 × 4 splitter example**

.. code-block:: python

    import fnpcell.all as fp
    from gpdk import all as pdk
    from gpdk.technology import get_technology

    TECH = get_technology()


    class Splitter(fp.PCell):
        stage: int = fp.IntParam(min=1, max=3, default=3)

        def build(self):
            insts, elems, ports = super().build()
            # Extend the three arms.
            mmi = pdk.Mmi(
                n_inputs=1, n_outputs=2, mid_wav_core_width=8, trace_spacing=5,
            )
            lead = pdk.Straight(length=8)
            feed = fp.place(lead, "op_1", at=mmi["op_0"])
            lower = fp.place(lead, "op_0", at=mmi["op_1"])
            upper = fp.place(lead, "op_0", at=mmi["op_2"])
            parts = [mmi, feed, lower, upper]

            if self.stage == 1:
                bare = fp.Device(name="extensions", content=parts)
                insts += bare
                ports += bare.ports
                return insts, elems, ports

            # Expose only the free ends.
            unit = fp.Device(
                name="extended_mmi", content=parts,
                ports=[
                    feed["op_0"].with_name("in"),
                    lower["op_1"].with_name("lo"),
                    upper["op_1"].with_name("hi"),
                ],
            )
            insts += unit
            if self.stage == 2:
                ports += unit.ports
                return insts, elems, ports

            # Place two more copies and connect both branches.
            bottom = fp.place(unit, "in", at=(90, -22))
            top = fp.place(unit, "in", at=(90, 22))
            links = fp.create_links(specs=[
                fp.LinkBetween(unit["lo"], bottom["in"]),
                fp.LinkBetween(unit["hi"], top["in"]),
            ])
            insts += bottom, top
            insts += links

            # Expose only the input and the four free outputs.
            ports += unit["in"]
            ports += bottom["lo"].with_name("out1"), bottom["hi"].with_name("out2")
            ports += top["lo"].with_name("out3"), top["hi"].with_name("out4")
            return insts, elems, ports


    bare = Splitter(stage=1)
    print(len(bare.ports))
    fp.plot(bare)

    unit = Splitter(stage=2)
    fp.plot(unit)

    result = Splitter(name="splitter_1x4")
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__), max_port_depth=1)
    # Hide the cladding only in the final preview.
    fp.plot(result.layers_excluded(layers=[TECH.LAYER.FWG_CLD]))

For more on routing between instances, see :doc:`../04_Circuit/circuit_waveguide_routing`.
For a larger tree, see :doc:`../04_examples/circuit_mmi_tree`.

.. _patching-a-device-with-with-patches:

Device Patches
--------------

If a device already has the ports you need, pass a list of additional
elements to ``device.with_patches()``. The returned device includes the
new elements and keeps the original ports. You can still use the
unmodified device elsewhere.

Place two rows of M1 squares beside a 36 µm waveguide. Use the output
of the marked waveguide to place a 12 µm extension.

.. image:: image/assembly_patches.png
   :width: 660px
   :align: center
   :alt: Original straight waveguide, marked waveguide and marked waveguide with a 12 µm extension.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk import all as pdk
    from gpdk.technology import get_technology

    TECH = get_technology()
    L = TECH.LAYER


    class PatchedWaveguides(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            wire = pdk.Straight(length=36)
            square = fp.el.Rect(width=2, height=2, center=(0, 0), layer=L.M1_DRW)
            markers = [
                square.translated(x, y)
                for x in range(3, 36, 6) for y in (-5, 5)
            ]
            marked = wire.with_patches(markers)
            tail = fp.place(pdk.Straight(length=12), "op_0", at=marked["op_1"])
            extended = fp.Device(
                name="extended_wire", content=[marked, tail],
                ports=[marked["op_0"], tail["op_1"]],
            )

            # Compare the original, patched and extended waveguides.
            insts += wire.translated(0, 14)
            insts += marked
            insts += extended.translated(0, -14)
            return insts, elems, ports


    result = PatchedWaveguides(name="patches")
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

The middle row keeps ``op_1`` at x = 36 µm. In the bottom row, the
extension starts at that port and ends at x = 48 µm. The markers
stop at the original section. Here ``extended`` uses ``fp.Device``
to expose the new endpoint. For another use of ``with_patches()``,
see :doc:`../04_examples/dummy_fill_exclusion`.

Library
-------

Use ``library += device`` to add one cell or ``library += [a, b]``
to add several. A library can hold multiple top-level cells.
If two components should appear together whenever you place them,
put both references in a parent device and add the parent to the library.

Device and Library
~~~~~~~~~~~~~~~~~~

Create two instances of ``Pad`` on different layers and shift the second
one 24 µm along x. Add both directly to the first library. For the second
library, pass the same two instances to ``PadPair`` and add only this
parent cell to the library.

.. image:: image/assembly_library.png
   :width: 660px
   :align: center
   :alt: The pair cell places the M1 pad at x = 0 and the M2 pad at x = 24 µm.

The Layout View shows ``pair``. To see how the two exports differ,
compare the cell references in the GDS files.

.. image:: image/assembly_hierarchy.png
   :width: 660px
   :align: center
   :alt: Two separate top-level pad cells compared with a single parent cell referencing both pads.

In ``separate.gds``, ``pad_A`` and ``pad_B`` are independent top-level
cells. The translation is part of the geometry in ``pad_B``.
In ``together.gds``, ``pair`` is the only top-level cell. Its reference
to ``pad_B`` carries the translation, so the pad itself remains centered
at its local origin. Place ``pair`` to reuse both pads at the same spacing.

.. code-block:: python

    from pathlib import Path

    import fnpcell.all as fp
    from gpdk.technology import get_technology

    TECH = get_technology()
    L = TECH.LAYER


    class Pad(fp.PCell):
        layer: fp.ILayer = fp.LayerParam()

        def build(self):
            insts, elems, ports = super().build()
            elems += fp.el.Rect(width=12, height=8, center=(0, 0), layer=self.layer)
            return insts, elems, ports


    class PadPair(fp.PCell):
        first: fp.IDevice = fp.DeviceParam()
        second: fp.IDevice = fp.DeviceParam()

        def build(self):
            insts, elems, ports = super().build()
            insts += self.first, self.second
            return insts, elems, ports


    a = Pad(name="pad_A", layer=L.M1_DRW)
    b = Pad(name="pad_B", layer=L.M2_DRW)
    placed = b.translated(24, 0)

    # Export two independent cells.
    folder = Path(__file__).resolve().parent / "local"
    folder.mkdir(exist_ok=True)
    separate = fp.Library()
    separate += [a, placed]
    fp.export_gds(separate, file=folder / "separate.gds")

    # Keep the offset in a parent cell.
    pair = PadPair(name="pair", first=a, second=placed)
    together = fp.Library()
    together += pair
    fp.export_gds(together, file=folder / "together.gds")
    fp.plot(together)

See :doc:`gds_export` for cell naming and port marker settings.
