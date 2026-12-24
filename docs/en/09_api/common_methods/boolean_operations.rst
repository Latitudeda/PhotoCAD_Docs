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

Use ``device.polygon_set()`` to extract polygons from a layout. The
example places three overlapping rectangles on each of two metal
layers. Compare the boundaries of the individual rectangles with
the outline of their union.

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

Omitting ``layer`` in ``polygon_set()`` can combine geometry from
different layers in one set. To keep the layers separate, use
``polygon_sets()``. It returns a tuple with one set per requested
layer and selects all layers by default. Set ``union=False`` to
preserve individual polygons within each set.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER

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
   result = fp.Device(name="rows_and_sets", content=[
       device,
       fp.el.Group(separate).translated(0, -9),
       fp.el.Group(merged).translated(0, -18),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. figure:: ../image/bool_polygon_set.png
   :align: center
   :width: 640px
   :alt: Two original rows of rectangles followed by separate and merged M1 polygons.

   The top two rows show the original M2 and M1 rectangles. The third
   row keeps the three M1 polygons separate. The bottom row shows
   their union as a single rectangle.

The first line prints ``3 1``. Each M1 rectangle covers 60 µm².
The two overlaps each cover 18 µm², so the union covers 144 µm².
The second line prints ``True False`` because both layers contain
polygons. Use ``is_empty()`` to check a layer before accessing its
polygons.

When the input polygons are already available, ``fp.el.PolygonSet``
groups the three rectangles directly. In this example, ``grouped``
contains three polygons and ``combined`` contains one.

Basic Boolean Operations
------------------------

The right edge of rectangle A divides circle B in half. Both shapes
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
     - All points in either shape.
   * - Intersection
     - ``A & B``
     - Only the overlap.
   * - Difference
     - ``A - B``
     - The part of A outside B.
   * - Exclusive OR
     - ``A ^ B``
     - The parts belonging to exactly one shape.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER

   # The right edge of A passes through the center of B.
   a = fp.el.Rect(width=12, height=12, center=(-2, 0), layer=L.M1_DRW)
   b = fp.el.Circle(radius=5, origin=(4, 0), layer=L.M1_DRW)
   print(a.intersects(b))

   union = a | b
   overlap = a & b
   difference = a - b
   exclusive = a ^ b

   # Place the six views in two rows.
   result = fp.Device(name="same_layer", content=[
       a, b.translated(24, 0), fp.el.Group(union).translated(48, 0),
       fp.el.Group(overlap).translated(0, -20),
       fp.el.Group(difference).translated(24, -20),
       fp.el.Group(exclusive).translated(48, -20),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. figure:: ../image/bool_basic_boolean_operations.png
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
polygon sets from different layers and assign the result to ``layer``.
For ``boolean_sub()``, the first argument is the shape to keep and
each subsequent operand removes material from it.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER

   # Use different layers for the two inputs.
   a = fp.el.Rect(width=12, height=12, center=(-2, 0), layer=L.M1_DRW)
   b = fp.el.Circle(radius=5, origin=(4, 0), layer=L.M2_DRW)
   ops = fp.el.PolygonSet

   # Write the four results to MT.
   union = ops.boolean_or(a, b, layer=L.MT_DRW)
   overlap = ops.boolean_and(a, b, layer=L.MT_DRW)
   difference = ops.boolean_sub(a, b, layer=L.MT_DRW)
   exclusive = ops.boolean_xor(a, b, layer=L.MT_DRW)

   result = fp.Device(name="across_layers", content=[
       a, b.translated(24, 0), fp.el.Group(union).translated(48, 0),
       fp.el.Group(overlap).translated(0, -20),
       fp.el.Group(difference).translated(24, -20),
       fp.el.Group(exclusive).translated(48, -20),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. figure:: ../image/bool_boolean_across_layers.png
   :align: center
   :width: 640px
   :alt: An M1 rectangle and M2 circle produce four results on MT.

   The first two shapes are on ``M1_DRW`` and ``M2_DRW``. Toggle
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

   # Trace the outer edges and the opening of the U.
   shape = fp.el.Polygon(
       raw_shape=[
           (-8, -6), (8, -6), (8, 6), (4, 6),
           (4, -2), (-4, -2), (-4, 6), (-8, 6),
       ],
       layer=L.M1_DRW,
   )
   device = fp.Device(name="u_shape", content=[shape])
   original = device.polygon_set(layer=L.M1_DRW)

   # Leave a 2 µm margin on each side.
   frame = fp.g.Rect(width=20, height=16, center=(0, 0))
   padded = original.inverted(frame)

   # Use the exact bounds of the original device.
   (x0, y0), (x1, y1) = fp.get_bounding_box(device)
   bounds = fp.g.Shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
   tight = original.inverted(bounds)

   result = fp.Device(name="inverted_u", content=[
       device,
       fp.el.Group(padded).translated(26, 0),
       fp.el.Group(tight).translated(52, 0),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. figure:: ../image/bool_inversion.png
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

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER

   # Round both corners of the waveguide path.
   path = fp.g.Path.smooth(
       [(0, 0), (30, 0), (30, 30), (60, 30)],
       bend_factory=fp.g.CircularBendFactory(radius=12),
   )
   wire = TECH.WG.FWG.C.WIRE(curve=path)
   device = fp.Device(name="route", content=[wire])

   # Subtract the core from the cladding.
   core = device.polygon_set(layer=L.FWG_COR)
   cladding = device.polygon_set(layer=L.FWG_CLD)
   trench = fp.el.PolygonSet.boolean_sub(
       cladding, core, layer=L.FWG_TRE
   )

   # Export the trench layer on its own.
   result = fp.Device(name="waveguide_trench", content=[trench])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   # Preview the original waveguide, then the exported trench.
   fp.plot(device)
   fp.plot(library)

.. figure:: ../image/bool_waveguide_original.png
   :align: center
   :width: 640px
   :alt: The original waveguide with core and cladding on two layers.

   The first Layout View shows the original waveguide. Toggle
   ``FWG_COR`` and ``FWG_CLD`` to inspect each input separately.

.. figure:: ../image/bool_waveguide_trench.png
   :align: center
   :width: 640px
   :alt: Two trench strips on FWG_TRE following the bends.

   The two strips follow the core through both bends. The exported
   device contains only the trench polygons on ``FWG_TRE``.
