Element and Cell Operations
===========================

A metal mark may consist of several rectangles. A splitter may contain
three MMIs and the waveguides between them. In both cases you can move
the parts together. For the splitter, you also need to decide which
ports the next circuit can connect to.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Task
     - Interface
   * - Move several shapes on one layer together.
     - ``fp.el.Group``
   * - Combine different layers or add a label to a device instance.
     - ``fp.Composite``
   * - Define a reusable unit with its own external ports.
     - ``fp.Device``
   * - Add shapes to a device and keep its existing ports.
     - ``device.with_patches()``
   * - Export several cells in one GDS file.
     - ``fp.Library``

Save each example that starts with imports as a separate Python script.
Run it in a PhotoCAD project with the GPDK. The scripts write GDS files
to the ``local`` folder beside them. The figures below add labels,
arrows and dimensions to the Layout Views for illustration. These
annotations appear only in the guide.

Group
-----

``fp.el.Group(*primitives)`` takes one or more shapes on the **same layer**.
Pass the shapes individually or unpack a list with ``*``. You can set
``origin=(x, y)`` to offset the group from its local coordinates.
For shapes on different layers, use ``fp.Composite``.

Grouping Shapes
~~~~~~~~~~~~~~~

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

    # Start with an L and add a short bar at its open end.
    bars = [
        fp.el.Rect(width=2, height=12, center=(-5, 0), layer=L.M1_DRW),
        fp.el.Rect(width=12, height=2, center=(0, -5), layer=L.M1_DRW),
    ]
    corner = fp.el.Group(*bars)
    tip = fp.el.Rect(width=2, height=5, center=(5, -3.5), layer=L.M1_DRW)
    mark = corner.appended(tip)
    turned = mark.rotated(degrees=90).translated(36, 0)

    result = fp.Device(name="marks", content=[
        corner, mark.translated(18, 0), turned,
        mark.with_layer(L.M2_DRW).translated(54, 0),
    ])
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

From left to right, the first two shapes show the effect of ``appended()``.
The third is the same mark rotated by 90 degrees. On the right,
``with_layer()`` moves all three bars to M2 in the new copy.
The outlines at the overlaps are still visible because grouping keeps
the individual rectangles. To merge their outlines, see :doc:`boolean_operations`.

Grouping Boolean Results
~~~~~~~~~~~~~~~~~~~~~~~~

Cutting a slot through a plate leaves two separate polygons. Pass the
resulting ``PolygonSet`` directly to ``fp.el.Group()`` to rotate both
pieces about the same point in one call.

.. image:: image/assembly_cut.png
   :width: 660px
   :align: center
   :alt: Subtract the dashed slot and rotate both pieces by 90 degrees, keeping the 4 µm gap.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk.technology import get_technology

    TECH = get_technology()
    L = TECH.LAYER

    plate = fp.el.Rect(width=16, height=12, center=(0, 0), layer=L.M1_DRW)
    slot = fp.el.Rect(width=4, height=16, center=(0, 0), layer=L.M1_DRW)
    pieces = plate - slot
    pair = fp.el.Group(pieces)

    result = fp.Device(name="cut_plate", content=[
        plate, pair.translated(22, 0),
        pair.rotated(degrees=90).translated(44, 0),
    ])
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

The dashed rectangle marks the area removed from the plate. The two
pieces rotate together, keeping the 4 µm gap between them.

Composite
---------

``fp.Composite(*elements)`` accepts shapes, groups and device instances.
Each element keeps its own layer information. Apply a transformation
to the composite when all the elements should move together.

Combining Multiple Layers
~~~~~~~~~~~~~~~~~~~~~~~~~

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

    bottom = fp.el.Rect(width=16, height=16, center=(0, 0), layer=L.M1_DRW)
    top = fp.el.Rect(width=12, height=12, center=(0, 0), layer=L.M2_DRW)
    via = fp.el.Rect(width=1, height=1, center=(0, 0), layer=L.VIA1_DRW)
    cuts = via.new_array(
        cols=5, rows=5, col_width=2, row_height=2,
        reposition_origin=fp.Alignment.MIDDLE_CENTER,
    )
    pad = fp.Composite(bottom, top, cuts)

    # Show the separate layers followed by the complete pad.
    result = fp.Device(name="pad_layers", content=[
        bottom, top.translated(20, 0), cuts.translated(40, 0),
        pad.translated(60, 0),
    ])
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

The first three positions show the individual layers. The call to
``pad.translated(60, 0)`` moves all three to the last position.
When running the script, toggle M1 and M2 in the Layout View to inspect the via array.

Combining Shapes and Devices
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Start with three separate elements. The MMI comes from ``pdk.Mmi1x2()``.
For the frame, extend the MMI's :doc:`bounding_box` by 2 µm on each side
and subtract a copy inset by 0.4 µm. This leaves a thin border on M1.
Create the letters “MMI” separately with ``fp.el.Label`` on ``TEXT_NOTE``.

.. image:: image/assembly_parts.png
   :width: 660px
   :align: center
   :alt: The MMI, a hollow M1 frame and a text label shown separately.

The first view offsets the frame and label just for inspection.
To assemble them, use the original frame centered on the MMI and
place the label above it. The left side below shows the resulting
``fp.Composite``. The right side shows a copy shifted 60 µm to the
right with the same frame and label.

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

    # Show the three parts side by side for inspection only.
    parts = fp.Device(name="parts_preview", content=[
        mmi, frame.translated(50, 0), label.translated(99, -1.5),
    ])
    fp.plot(parts)

    # Center the frame on the MMI and position the label above it.
    tagged = fp.Composite(mmi, frame, label.translated(12, 10))
    copy = tagged.translated(60, 0)
    result = fp.Device(name="tagged_mmi", content=[tagged, copy])
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__))
    fp.plot(result)

A composite has no external port list. To create a cell with the
original MMI ports, use the unshifted ``tagged`` from the example. The port
coordinates and the MMI then share the same local origin.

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
     - Shapes, placed instances and routes that make up the cell.
   * - ``ports``
     - Terminals to expose on the device. Omitting this argument leaves
       the device with no external ports, even when its children have ports.
   * - ``transform``
     - Transformation applied to the reference, including its ports.
   * - ``properties``
     - Optional properties attached to the reference.

Creating a Device
~~~~~~~~~~~~~~~~~

This script builds a 1 × 4 splitter in three steps. It first extends the
three arms of a 1 × 2 MMI by 8 µm. It then exposes the free ends of the
extensions and uses three instances of this unit to build the splitter.
The complete script follows the third Layout View.

.. image:: image/assembly_bare.png
   :width: 660px
   :align: center
   :alt: An MMI with one input extension and two output extensions, without external port labels.

The first plot shows all four components. The script prints ``0`` for
``len(bare.ports)`` because ``content=parts`` supplies only the layout.
The child ports are still accessible through ``feed``, ``lower`` and ``upper``.

Exposing Ports
~~~~~~~~~~~~~~

The second device uses the same ``parts``. At the input, ``fp.place()``
attaches ``feed["op_1"]`` to the MMI, leaving ``feed["op_0"]`` free.
At each output the free end is ``op_1``. Give these two ends distinct
names so a route can select the correct branch.

.. image:: image/assembly_unit.png
   :width: 660px
   :align: center
   :alt: The same MMI with in at the left, hi at the upper right and lo at the lower right.

``unit["in"]`` is at x = −8 µm. Both outputs are at x = 43 µm,
with ``unit["lo"]`` at y = −2.5 µm and ``unit["hi"]`` at y = 2.5 µm.
The three junctions at the MMI are internal to the device.
See :doc:`port_operations` for more ways to select and rename ports.

Reusing a Device
~~~~~~~~~~~~~~~~

``fp.place()`` positions two more references by their ``in`` ports.
The lower branch connects ``unit["lo"]`` to ``bottom["in"]`` and
the upper branch connects ``unit["hi"]`` to ``top["in"]``.
Include the two routes from ``fp.create_links()`` in the parent
device along with the three instances.

.. image:: image/assembly_splitter.png
   :width: 660px
   :align: center
   :alt: A 1 × 4 splitter with the lower two outputs numbered 1 and 2 and the upper outputs numbered 3 and 4.

The parent exposes one input and four outputs, numbered from bottom
to top. The final preview hides the cladding to show the routes.
The exported GDS keeps the cladding. ``max_port_depth=1`` limits the
exported port markers to the parent level. The ``ports`` argument
determines which ports belong to that level.

**Complete 1 × 4 splitter example**

.. code-block:: python

    import fnpcell.all as fp
    from gpdk import all as pdk
    from gpdk.technology import get_technology

    TECH = get_technology()

    # Extend the three arms.
    mmi = pdk.Mmi(n_inputs=1, n_outputs=2, mid_wav_core_width=8, trace_spacing=5)
    lead = pdk.Straight(length=8)
    feed = fp.place(lead, "op_1", at=mmi["op_0"])
    lower = fp.place(lead, "op_0", at=mmi["op_1"])
    upper = fp.place(lead, "op_0", at=mmi["op_2"])
    parts = [mmi, feed, lower, upper]
    bare = fp.Device(name="extensions", content=parts)
    print(len(bare.ports))
    fp.plot(bare)

    # Expose only the free ends.
    unit = fp.Device(
        name="extended_mmi", content=parts,
        ports=[
            feed["op_0"].with_name("in"),
            lower["op_1"].with_name("lo"),
            upper["op_1"].with_name("hi"),
        ],
    )
    fp.plot(unit)

    # Place two more copies and connect both branches.
    bottom = fp.place(unit, "in", at=(90, -22))
    top = fp.place(unit, "in", at=(90, 22))
    links = fp.create_links(specs=[
        fp.LinkBetween(unit["lo"], bottom["in"]),
        fp.LinkBetween(unit["hi"], top["in"]),
    ])
    result = fp.Device(
        name="splitter_1x4", content=[unit, bottom, top, *links],
        ports=[
            unit["in"],
            bottom["lo"].with_name("out1"), bottom["hi"].with_name("out2"),
            top["lo"].with_name("out3"), top["hi"].with_name("out4"),
        ],
    )
    fp.export_gds(result, file=TECH.OUTPUT.local_output_file(__file__), max_port_depth=1)
    # Hide the cladding only in the final preview.
    fp.plot(result.layers_excluded(layers=[TECH.LAYER.FWG_CLD]))

For more on routing between instances, see :doc:`../04_Circuit/circuit_waveguide_routing`.
For a larger tree, see :doc:`../04_examples/circuit_mmi_tree`.

Patching a Device with ``with_patches()``
------------------------------------------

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
    result = fp.Device(name="patches", content=[
        wire.translated(0, 14), marked, extended.translated(0, -14),
    ])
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

Export the same two pads twice. In both cases, the second pad has
a 24 µm offset along x. The difference is where the file stores that
offset and which cells you can select at the top level.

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

    pad = fp.el.Rect(width=12, height=8, center=(0, 0), layer=L.M1_DRW)
    a = fp.Device(name="pad_A", content=[pad])
    b = fp.Device(name="pad_B", content=[pad.with_layer(L.M2_DRW)])
    placed = b.translated(24, 0)

    # Export two independent cells.
    folder = Path(__file__).resolve().parent / "local"
    folder.mkdir(exist_ok=True)
    separate = fp.Library()
    separate += [a, placed]
    fp.export_gds(separate, file=folder / "separate.gds")

    # Keep the offset in a parent cell.
    pair = fp.Device(name="pair", content=[a, placed])
    together = fp.Library()
    together += pair
    fp.export_gds(together, file=folder / "together.gds")
    fp.plot(together)

See :doc:`gds_export` for cell naming and port marker settings.
