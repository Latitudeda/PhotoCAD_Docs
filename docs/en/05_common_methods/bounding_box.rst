Bounding Box
============

Use ``fp.get_bounding_box()`` to find how much space a device occupies
or to place another device at a fixed distance from its edge. The
bounding box is the smallest rectangle aligned with the x and y axes
that encloses the layout geometry included in the calculation.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 24 18 58

   * - Parameter
     - Default
     - Description
   * - ``target``
     - Required
     - The element, cell, instance or library to measure.
   * - ``exclude_layers``
     - ``()``
     - Layers to ignore when calculating the bounds.

The result is a pair of coordinates in µm. The first point
``(x_min, y_min)`` is the lower left corner and the second point
``(x_max, y_max)`` is the upper right corner.

Basic Usage
-----------

The following examples each export a GDS file and open the PhotoCAD
Layout View. Run each code block as a separate script.

``BendBounds`` measures a Bézier bend. Subtract the minimum
coordinates from the maximum coordinates to get the width and height.
Use the lower left corner to draw the box on ``DEVREC_NOTE``.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class BendBounds(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           bend = pdk.BendBezier(
               start=(0, 0), controls=[(30, 30)], end=(60, 0),
               waveguide_type=TECH.WG.FWG.C.WIRE,
           )

           (x_min, y_min), (x_max, y_max) = fp.get_bounding_box(bend)
           width = x_max - x_min
           height = y_max - y_min
           center = ((x_min + x_max) / 2, (y_min + y_max) / 2)
           print("Bounds:", (x_min, y_min), (x_max, y_max))
           print("Width:", width, "Height:", height, "Center:", center)

           box = fp.el.Rect(
               width=width, height=height, bottom_left=(x_min, y_min),
               layer=L.DEVREC_NOTE,
           )
           insts += bend
           elems += box
           return insts, elems, ports


   result = BendBounds()

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/bbox_basic.png
   :width: 680px
   :align: center
   :alt: A hatched rectangle encloses the bend, including its cladding.

The bend spans 60 µm between its endpoints, but the cladding extends
past both ends. The box measures approximately **63.15 µm by 18.80 µm**
and its center is at **(30.00, 7.83) µm**.

Bounding Box after Transformation
---------------------------------

Measure each bend after rotation so that the box fits its new
orientation. ``BendRow(gap=10)`` moves each box and its bend together,
aligning the lower edges at y = 0. It advances ``left`` by the measured
width plus the 10 µm gap.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class BendRow(fp.PCell):
       gap: float = fp.PositiveFloatParam()

       def build(self):
           insts, elems, ports = super().build()
           bend = pdk.BendBezier(
               start=(0, 0), controls=[(30, 30)], end=(60, 0),
               waveguide_type=TECH.WG.FWG.C.WIRE,
           )

           left = 0
           for angle in (0, 45, 90):
               rotated = bend.rotated(degrees=angle)
               (x0, y0), (x1, y1) = fp.get_bounding_box(rotated)
               box = fp.el.Rect(
                   width=x1 - x0, height=y1 - y0, bottom_left=(x0, y0),
                   layer=L.DEVREC_NOTE,
               )

               # Align the lower edges and leave a gap between boxes.
               dx, dy = left - x0, -y0
               insts += rotated.translated(dx, dy)
               elems += box.translated(dx, dy)
               left += x1 - x0 + self.gap
           return insts, elems, ports


   result = BendRow(gap=10)
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/bbox_rotation.png
   :width: 680px
   :align: center
   :alt: Bends at 0, 45 and 90 degrees with aligned lower edges and 10 µm gaps between boxes.

From left to right, the bends are rotated by 0°, 45° and 90°.
The boxes stay aligned with the axes. At 90°, the width and height
of the original box swap places.

Excluding Layers
----------------

An input marker extends beyond the left end of the bend. To measure
the bend alone, pass the marker and label layers to ``exclude_layers``.
``FilteredBounds`` places two copies of ``MarkedBend`` side by side.
Only the bounding box changes.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class MarkedBend(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           bend = pdk.BendBezier(
               start=(0, 0), controls=[(30, 30)], end=(60, 0),
               waveguide_type=TECH.WG.FWG.C.WIRE,
           )

           marker = fp.el.Rect(
               width=12, height=3, center=(-6, 0), layer=L.PINREC_NOTE,
           )
           label = fp.el.Text(
               content="IN", anchor=fp.Alignment.MIDDLE_CENTER,
               at=(-6, 5), layer=L.PINREC_TEXT,
           )
           insts += bend
           elems += marker, label
           return insts, elems, ports


   class FilteredBounds(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           device = MarkedBend()
           full = fp.get_bounding_box(device)
           filtered = fp.get_bounding_box(
               device, exclude_layers=[L.PINREC_NOTE, L.PINREC_TEXT],
           )

           # Keep the same device in both views.
           for offset, bounds in [(0, full), (90, filtered)]:
               (x0, y0), (x1, y1) = bounds
               box = fp.el.Rect(
                   width=x1 - x0, height=y1 - y0, bottom_left=(x0, y0),
                   layer=L.DEVREC_NOTE,
               )
               insts += device.translated(offset, 0)
               elems += box.translated(offset, 0)
           return insts, elems, ports


   result = FilteredBounds()

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/bbox_exclude_layers.png
   :width: 680px
   :align: center
   :alt: The left box includes the input marker. The right box stops at the bend while the marker remains visible.

On the left, the box extends to the outer edge of the marker.
On the right, it stops at the cladding. Excluding the two layers
reduces the measured width from **73.57 µm** to **63.15 µm**.
