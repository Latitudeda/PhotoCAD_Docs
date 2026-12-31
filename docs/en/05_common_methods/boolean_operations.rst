Boolean Operations
==================

Boolean operations combine or subtract layout polygons. For example,
subtracting a waveguide core from its cladding gives the two strips
that form the trench. Use the operators directly for polygons on the
same layer, or specify an output layer with ``fp.el.PolygonSet``.

Each example runs as a separate Python script and exports a GDS file
to the ``local`` folder. Each figure shows the PhotoCAD Layout View
produced by the corresponding ``fp.plot()`` call.

Polygon Set
-----------

Inside ``MetalRows.build()``, ``fp.Device`` groups three overlapping
rectangles on M1 and three on M2. Use ``device.polygon_set()`` to
extract the M1 polygons. Compare the boundaries of the individual
rectangles with the outline of their union.

.. list-table::
   :header-rows: 1
   :widths: 23 22 55

   * - Parameter
     - Default
     - Description
   * - ``layer``
     - ``None``
     - Select one layer for ``polygon_set()``.
   * - ``layers``
     - ``None``
     - Select layers for ``polygon_sets()``.
   * - ``union``
     - ``True``
     - Merge overlapping polygons within each set.

Omitting ``layer`` in ``polygon_set()`` can combine polygons from
different layers in one set. To keep the layers separate, use
``polygon_sets()``. It returns a tuple with one set per requested
layer and selects all layers by default. Set ``union=False`` to
preserve individual polygons within each set.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class MetalRows(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           # Place three overlapping rectangles on each metal layer.
           bottom = [
               fp.el.Rect(width=10, height=6, center=(x, 0), layer=L.M1_DRW)
               for x in (-7, 0, 7)
           ]
           top = [rect.with_layer(L.M2_DRW).translated(0, 9) for rect in bottom]
           device = fp.Device(name="metal_rows", content=bottom + top)

           # Compare individual polygons with their union.
           separate = device.polygon_set(layer=L.M1_DRW, union=False)
           merged = device.polygon_set(layer=L.M1_DRW)
           print(len(separate.polygons), len(merged.polygons))

           # Request one set per layer.
           m1, m2 = device.polygon_sets(layers=[L.M1_DRW, L.M2_DRW])
           print(m1.has_content(), m2.is_empty())

           # Build sets directly from elements.
           grouped = fp.el.PolygonSet(bottom, layer=L.M1_DRW)
           combined = fp.el.PolygonSet.from_polygons(bottom, union=True)

           # Compare the original rows and the two extraction modes.
           insts += device
           elems += fp.el.Group(separate).translated(0, -9)
           elems += fp.el.Group(merged).translated(0, -18)
           return insts, elems, ports


   result = MetalRows(name="rows_and_sets")
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/bool_polygon_set.png
   :align: center
   :width: 640px
   :alt: Two original rows of rectangles followed by separate and merged M1 polygons.

The top two rows show the original M2 and M1 rectangles. The third
row keeps the three M1 polygons separate. The bottom row shows
their union as a single rectangle.

The first line prints ``3 1``. Each M1 rectangle covers 60 µm².
The two overlaps each cover 18 µm², so the union covers 144 µm².
Both polygon sets contain polygons, so ``m1.has_content()`` returns
``True`` and ``m2.is_empty()`` returns ``False``.

When the input polygons are already available, ``fp.el.PolygonSet``
groups the three rectangles directly. In this example, ``grouped``
contains three polygons and ``combined`` contains one.

Basic Boolean Operations
------------------------

The right edge of rectangle A divides circle B in half. Both polygons
are on ``M1_DRW``. The call to ``intersects()`` returns ``True`` because
they share an area. Two rectangles that only touch along an edge
return ``False``.

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - Operation
     - Operator
     - Area retained
   * - Union
     - ``A | B``
     - All of A and B, including the overlap.
   * - Intersection
     - ``A & B``
     - Only the overlap.
   * - Difference
     - ``A - B``
     - The part of A outside B.
   * - Exclusive OR
     - ``A ^ B``
     - The parts of A and B outside their overlap.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class BooleanOperations(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           # The right edge of A passes through the center of B.
           a = fp.el.Rect(width=12, height=12, center=(-2, 0), layer=L.M1_DRW)
           b = fp.el.Circle(radius=5, origin=(4, 0), layer=L.M1_DRW)
           print(a.intersects(b))  # True

           union = a | b
           overlap = a & b
           difference = a - b
           exclusive = a ^ b

           # Place the six views in two rows.
           elems += a
           elems += b.translated(24, 0)
           elems += fp.el.Group(union).translated(48, 0)
           elems += fp.el.Group(overlap).translated(0, -20)
           elems += fp.el.Group(difference).translated(24, -20)
           elems += fp.el.Group(exclusive).translated(48, -20)
           return insts, elems, ports


   result = BooleanOperations()
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/bool_basic_boolean_operations.png
   :align: center
   :width: 640px
   :alt: A rectangle and a circle followed by their union, intersection, difference and exclusive OR.

Read each row from left to right. The top row shows A, B and their
union. The bottom row shows the intersection, difference and
exclusive OR. Reversing the subtraction to ``B - A`` leaves the
right half of the circle.

Boolean Operations Across Layers
--------------------------------

Move B to ``M2_DRW`` while keeping A on ``M1_DRW``. The operators above
require matching layers. The four methods below accept polygons or
polygon sets from different layers. ``LayerBooleans`` passes its
``output_layer`` to all four methods so you can change the destination
layer in one place.
For ``boolean_sub()``, each subsequent operand removes material from
the first polygon or polygon set.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class LayerBooleans(fp.PCell):
       output_layer: fp.ILayer = fp.LayerParam()

       def build(self):
           insts, elems, ports = super().build()
           # Use different layers for the two inputs.
           a = fp.el.Rect(width=12, height=12, center=(-2, 0), layer=L.M1_DRW)
           b = fp.el.Circle(radius=5, origin=(4, 0), layer=L.M2_DRW)
           ops = fp.el.PolygonSet

           # Write the four results to the selected output layer.
           union = ops.boolean_or(a, b, layer=self.output_layer)
           overlap = ops.boolean_and(a, b, layer=self.output_layer)
           difference = ops.boolean_sub(a, b, layer=self.output_layer)
           exclusive = ops.boolean_xor(a, b, layer=self.output_layer)

           elems += a
           elems += b.translated(24, 0)
           elems += fp.el.Group(union).translated(48, 0)
           elems += fp.el.Group(overlap).translated(0, -20)
           elems += fp.el.Group(difference).translated(24, -20)
           elems += fp.el.Group(exclusive).translated(48, -20)
           return insts, elems, ports


   result = LayerBooleans(output_layer=L.MT_DRW)
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/bool_boolean_across_layers.png
   :align: center
   :width: 640px
   :alt: An M1 rectangle and M2 circle produce four results on MT.

The rectangle is on ``M1_DRW`` and the circle is on ``M2_DRW``. Toggle
``MT_DRW`` to hide or show the four results. Their order matches
the single-layer example.

Inversion
---------

``inverted(bounding_shape)`` returns the area inside the boundary
that the input polygons leave uncovered. The U-shaped polygon below has an
8 µm by 8 µm opening. Compare the inverse with and without a margin.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class UMark(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           # Trace the outer edges and the opening of the U.
           elems += fp.el.Polygon(
               raw_shape=[
                   (-8, -6), (8, -6), (8, 6), (4, 6),
                   (4, -2), (-4, -2), (-4, 6), (-8, 6),
               ],
               layer=L.M1_DRW,
           )
           return insts, elems, ports


   class InversionExamples(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           device = UMark()
           original = device.polygon_set(layer=L.M1_DRW)

           # Leave a 2 µm margin on each side.
           frame = fp.g.Rect(width=20, height=16, center=(0, 0))
           padded = original.inverted(frame)

           # Use the exact bounds of the original device.
           (x0, y0), (x1, y1) = fp.get_bounding_box(device)
           bounds = fp.g.Shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
           tight = original.inverted(bounds)

           insts += device
           elems += fp.el.Group(padded).translated(26, 0)
           elems += fp.el.Group(tight).translated(52, 0)
           return insts, elems, ports


   result = InversionExamples(name="inverted_u")
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/bool_inversion.png
   :align: center
   :width: 640px
   :alt: A U-shaped polygon, its inverse with a margin and a square filling the opening.

With a 2 µm margin (middle), the opening connects to the area
around the U. With the exact bounding box (right), only the
8 µm square inside the U remains.

Waveguide Trench Generation
---------------------------

GPDK's ``example_fwg_trench.py`` uses the cladding as the first
operand and the core as the second. The example below applies
the same operation to a waveguide with two 90° bends.
``BentWaveguide(radius=12)`` sets a 12 µm radius for both bends.
Pass this instance to ``WaveguideTrench``. Its ``build()`` method
extracts both layers and adds only the difference to ``elems``.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class BentWaveguide(fp.PCell):
       radius: float = fp.PositiveFloatParam()

       def build(self):
           insts, elems, ports = super().build()
           # Round both corners of the waveguide path.
           path = fp.g.Path.smooth(
               [(0, 0), (30, 0), (30, 30), (60, 30)],
               bend_factory=fp.g.CircularBendFactory(radius=self.radius),
           )
           wire = TECH.WG.FWG.C.WIRE(curve=path)
           insts += wire
           return insts, elems, ports


   class WaveguideTrench(fp.PCell):
       device: fp.IDevice = fp.DeviceParam()

       def build(self):
           insts, elems, ports = super().build()
           # Subtract the core from the cladding.
           core = self.device.polygon_set(layer=L.FWG_COR)
           cladding = self.device.polygon_set(layer=L.FWG_CLD)
           trench = fp.el.PolygonSet.boolean_sub(
               cladding, core, layer=L.FWG_TRE
           )

           elems += trench
           return insts, elems, ports


   device = BentWaveguide(radius=12)
   # Export the trench layer on its own.
   result = WaveguideTrench(name="waveguide_trench", device=device)
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   # Preview the original waveguide, then the exported trench.
   fp.plot(device)
   fp.plot(library)

.. image:: image/bool_waveguide_original.png
   :align: center
   :width: 640px
   :alt: The original waveguide with core and cladding on two layers.

The first Layout View shows the original waveguide. Toggle
``FWG_COR`` and ``FWG_CLD`` to inspect each input separately.

.. image:: image/bool_waveguide_trench.png
   :align: center
   :width: 640px
   :alt: Two trench strips on FWG_TRE following the bends.

The two strips follow the core through both bends. The exported
device contains only the trench polygons on ``FWG_TRE``.
