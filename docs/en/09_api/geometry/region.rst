Region
======

``fp.g.Region`` groups shapes without assigning them to a layout layer.
You can transform the entire group or combine it with other shapes and
regions. To draw the group on a layer, pass the region and the layer to
``fp.el.PolygonSet``.
The class definition is in ``fnpcell`` > ``geometry`` > ``region.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``raw_shapes``
     - Iterable of ``IShape``
     - ``[a, b]``
     - Shapes to group in local coordinates. Defaults to an empty collection.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(9, 0)``
     - Position of the local origin after placement. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied to all shapes before placement at ``origin``.
       Defaults to the identity transform.

``region.shapes`` returns the shapes after placement. Overlapping shapes
keep their individual boundaries. Call ``merged()`` to return a new region
with overlapping shapes combined.

Basic Usage
-----------

The first row shows two overlapping rectangles, their merged outline, and
a copy of the group rotated with ``transform`` and placed with ``origin``.
The second row shows the intersection (``&``), difference (``-``), and
exclusive OR (``^``). The union (``|``) covers the same area as the merged
outline.

The first figure marks the vertices of each shape. The second shows the
same six regions on M1 using ``fp.el.PolygonSet`` and ``fp.plot``.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   library = fp.Library()

   # Keep two overlapping rectangles in one region
   a = fp.g.Rect(width=8, height=6, bottom_left=(0, 0))
   b = fp.g.Rect(width=6, height=6, bottom_left=(4, 2))
   grouped = fp.g.Region(raw_shapes=[a, b])
   merged = grouped.merged()

   # Rotate the whole group about the local origin, then translate it
   placed = fp.g.Region(
       raw_shapes=[a, b],
       transform=fp.rotate(degrees=90),
       origin=(9, 0),
   )

   # Compare the Boolean operations with the same two inputs
   left = fp.g.Region([a])
   union = left | b
   overlap = left & b
   difference = left - b
   exclusive = left ^ b
   print("A intersects B:", left.intersects(b))
   print("Shapes before and after merging:", len(grouped.shapes), len(merged.shapes))
   print("Union area:", sum(shape.area for shape in union.shapes))

   examples = (
       ("Grouped", grouped), ("Merged", merged), ("Rotated and placed", placed),
       ("Intersection", overlap), ("A minus B", difference), ("Exclusive OR", exclusive),
   )

   # Plot the vertices of each shape before assigning a layer
   fig, axes = plt.subplots(2, 3, num=2, figsize=(9, 6), sharex=True, sharey=True)
   for i, (title, region) in enumerate(examples):
       ax = axes.flat[i]
       for j, shape in enumerate(region.shapes):
           x, y = zip(*shape.shape_points)
           color = f"C{j}"
           ax.fill(x, y, color=color, alpha=0.2)
           ax.plot(x, y, "o-", color=color, markersize=3, linewidth=1.4)
       ax.set(title=title, aspect="equal", xlim=(-1, 11), ylim=(-1, 11))
       ax.grid(alpha=0.2)
   fig.tight_layout()

   # Put each region on M1 and keep the same two-row arrangement
   layer = TECH.LAYER.M1_DRW
   elements = []
   for i, (_, region) in enumerate(examples):
       element = fp.el.PolygonSet(region, layer=layer)
       elements.append(element.translated(14 * (i % 3), -13 * (i // 3)))

   # Export and preview the layout
   device = fp.Device(name="geometry_region_examples", content=elements)
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_region_points.png
   :alt: Grouped, merged, and rotated rectangles above their intersection, difference, and exclusive OR
   :align: center
   :width: 640px

.. image:: ../image/geo_region_basic.png
   :alt: Six polygon sets on M1 in the same order as the region outlines
   :align: center
   :width: 640px

The two rectangles cover 48 and 36 square units. Their overlap covers
16 square units, so the union has an area of 68.

.. code-block:: text

   A intersects B: True
   Shapes before and after merging: 2 1
   Union area: 68.0
