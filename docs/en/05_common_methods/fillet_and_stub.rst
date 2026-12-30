Fillet and Stub
===============

Use ``fillet()`` to round a corner or ``stub()`` to cut it off with a
straight segment. Both methods return a new shape, polygon or polygon
set and leave the original outline unchanged.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 26 23 51

   * - Parameter
     - Default
     - Description
   * - ``bend_factory``
     - Required for ``fillet()``
     - A circular radius in µm or a function that creates a bend.
   * - ``stub_width``
     - Required for ``stub()``
     - Length of the straight segment across the corner, in µm.
   * - ``degrees_threshold``
     - ``None``
     - Process corners with an interior angle below this value in degrees.
   * - ``radians_threshold``
     - ``None``
     - Specify the same angle limit in radians instead of degrees.

Basic Usage
-----------

To include the four right angles of a rectangular pad, set
``degrees_threshold`` slightly above 90°. The example uses a 5 µm
radius for the fillet and a 7 µm straight segment for the chamfer.

Run each example as a separate script. Each script exports a GDS file
to the ``local`` folder and opens the PhotoCAD Layout View.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER
   pad = fp.el.Rect(width=20, height=16, center=(0, 0), layer=L.FWG_COR)

   rounded = pad.fillet(bend_factory=5, degrees_threshold=90.5)
   chamfered = pad.stub(stub_width=7, degrees_threshold=90.5)

   result = fp.Device(name="corner_types", content=[
       pad, rounded.translated(26, 0), chamfered.translated(52, 0),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/fillet_basic.png
   :width: 680px
   :align: center
   :alt: Original rectangular pad, rounded pad and chamfered pad from left to right.

From left to right, the original pad, the fillet and the chamfer.

The next example varies the corner size on the same 20 µm × 16 µm
pad. For a right angle, a fillet of radius 5 µm meets each edge 5 µm
from the corner. For a chamfer, measure ``stub_width`` along the
diagonal cut.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER
   pad = fp.el.Rect(width=20, height=16, center=(0, 0), layer=L.FWG_COR)

   # Compare circular radii above and chamfer lengths below.
   content = []
   for i, radius in enumerate((1, 3, 5)):
       rounded = pad.fillet(bend_factory=radius, degrees_threshold=90.5)
       content.append(rounded.translated(26 * i, 11))

   for i, width in enumerate((2, 4, 6)):
       chamfered = pad.stub(stub_width=width, degrees_threshold=90.5)
       content.append(chamfered.translated(26 * i, -11))

   result = fp.Device(name="corner_sizes", content=content)

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/fillet_sizes.png
   :width: 680px
   :align: center
   :alt: Top row with increasing fillet radii and bottom row with increasing chamfer lengths.

From left to right, the top row uses radii of 1, 3 and 5 µm.
The bottom row uses chamfer lengths of 2, 4 and 6 µm.

Angle Threshold
---------------

The trapezoid has a 45° corner at the lower right, two 90° corners
on the left and a 135° corner at the upper right. A threshold of
90° leaves the right angles intact. Raising it to 90.5° includes them.

The top row uses ``degrees_threshold`` for fillets. The bottom row
passes the same limits to ``radians_threshold`` for chamfers.

.. code-block:: python

   import math
   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER
   trap = fp.el.Polygon(
       [(0, 0), (30, 0), (10, 20), (0, 20)], layer=L.FWG_COR,
   )

   content = []
   for i, angle in enumerate((80, 90.5, 136)):
       rounded = trap.fillet(bend_factory=3, degrees_threshold=angle)
       chamfered = trap.stub(stub_width=5, radians_threshold=math.radians(angle))
       content.append(rounded.translated(36 * i, 26))
       content.append(chamfered.translated(36 * i, 0))

   result = fp.Device(name="corner_thresholds", content=content)

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/fillet_thresholds.png
   :width: 680px
   :align: center
   :alt: Fillets above and chamfers below at angle thresholds of 80, 90.5 and 136 degrees.

At 80° only the lower right corner changes. At 90.5° the two left
corners also change. At 136° all four corners change.

Custom Bend Factory
-------------------

To round a corner with an Euler bend, pass a function to
``bend_factory``. It takes the turning angle in radians and returns
the bend and its effective radius.

This example uses the effective radius of a 90° Euler bend as the
circular radius so that both profiles meet the edges at the same
points.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER
   pad = fp.el.Rect(width=20, height=16, center=(0, 0), layer=L.FWG_COR)


   def euler_factory(central_angle):
       bend = fp.g.EulerBend(radius_min=3, radians=central_angle)
       return bend, bend.radius_eff


   # Match the tangent points at each right angle.
   radius = fp.g.EulerBend(radius_min=3, degrees=90).radius_eff
   circular = pad.fillet(bend_factory=radius, degrees_threshold=90.5)
   euler = pad.fillet(bend_factory=euler_factory, degrees_threshold=90.5)

   result = fp.Device(name="corner_profiles", content=[
       circular, euler.with_layer(L.M1_DRW).translated(26, 0),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/fillet_custom.png
   :width: 680px
   :align: center
   :alt: A circular fillet on the left and an Euler fillet on the right.

The circular fillet is on the left and the Euler fillet is on the
right. The detail below overlays their upper right corners.

.. image:: image/fillet_detail.png
   :width: 680px
   :align: center
   :alt: The red Euler profile lies outside the blue circular arc between their shared tangent points.

The Euler bend (red) stays closer to the original corner than the
circular arc (blue) between the two tangent points.

Processing a Polygon Set
------------------------

Three parallel metal traces turn through 90°. Use ``polygon_set()``
to collect all three outlines on M2. Apply ``fillet()`` and ``stub()``
separately to the original set to compare the two corner profiles.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER

   # Route three parallel M2 traces around a right angle.
   lines = []
   for offset in (0, 10, 20):
       x = 36 - offset
       lines.append(fp.el.Polyline(
           raw_polyline_points=[(0, offset), (x, offset), (x, 36)],
           stroke_width=6, layer=L.M2_DRW,
       ))

   device = fp.Device(name="metal_lines", content=lines)
   traces = device.polygon_set(layer=L.M2_DRW)
   rounded = traces.fillet(bend_factory=2.8, degrees_threshold=90.5)
   chamfered = traces.stub(stub_width=4, degrees_threshold=90.5)

   result = fp.Device(name="trace_corners", content=[
       fp.el.Group(traces),
       fp.el.Group(rounded).translated(48, 0),
       fp.el.Group(chamfered).translated(96, 0),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/fillet_polygon_set.png
   :width: 680px
   :align: center
   :alt: Three parallel M2 traces with square, rounded and chamfered corners from left to right.

The original traces are on the left. The fillets in the center and
the chamfers on the right also affect the corners at both ends of
each trace.

**Shaping the corners of a union**

The union ``a | b`` removes the edges inside the overlap and creates
two inside corners where the rectangles meet. Apply ``fillet()`` or
``stub()`` directly to this polygon set to shape the entire outline.
The circles mark the same inside corner on the union and on each result.

.. image:: image/fillet_after_union.png
   :width: 680px
   :align: center
   :alt: Overlapping rectangles form a stepped outline. The same inside corner gets a 5 µm fillet or a 7 µm chamfer.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M2_DRW
   a = fp.el.Rect(width=28, height=18, center=(-7, -6), layer=layer)
   b = fp.el.Rect(width=28, height=18, center=(7, 6), layer=layer)

   # Merge the overlapping rectangles before shaping the corners.
   merged = a | b
   rounded = merged.fillet(bend_factory=5, degrees_threshold=90.5)
   chamfered = merged.stub(stub_width=7, degrees_threshold=90.5)

   # Show the inputs and union above the two alternatives.
   result = fp.Device(name="union_corners", content=[
       a, b,
       fp.el.Group(merged).translated(56, 0),
       fp.el.Group(rounded).translated(0, -46),
       fp.el.Group(chamfered).translated(56, -46),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)
