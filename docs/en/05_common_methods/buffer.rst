Buffer
======

Use ``buffered()`` to add clearance around a layout feature or to
create a smaller opening inside it. The method returns a new outline
and leaves the original geometry unchanged.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 22 23 55

   * - Parameter
     - Default
     - Description
   * - ``distance``
     - Required
     - Offset in µm. Positive values expand the filled area and negative values shrink it.
   * - ``join_type``
     - ``fp.JoinType.MITER``
     - How adjacent edges meet at a corner.
   * - ``miter_limit``
     - ``None``
     - Limits how far a mitered corner can extend relative to the offset distance.

For a polygon or polygon set on a layer, ``buffered()`` returns an
``fp.el.PolygonSet`` on the same layer. For a shape or region without
a layer, it returns an ``fp.g.Region``.

Basic Usage
-----------

A 2 µm margin around a 10 µm square pad makes it 14 µm wide.
Moving each edge inward by 0.5 µm gives a 9 µm square instead.
A large inward offset can remove a narrow feature entirely.

Run each example as a separate Python script. It exports a GDS file
to the ``local`` folder and opens the PhotoCAD Layout View.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M1_DRW


   class PadOffsets(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           pad = fp.el.Rect(width=10, height=10, center=(0, 0), layer=layer)

           # Allow extra space around the pad or inset the boundary.
           expanded = pad.buffered(2)
           inset = pad.buffered(-0.5)

           elems += pad
           elems += fp.el.Group(expanded).translated(18, 0)
           elems += fp.el.Group(inset).translated(36, 0)
           return insts, elems, ports


   result = PadOffsets(name="pad_offsets")
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/buffer_basic.png
   :width: 680px
   :align: center
   :alt: Square pads with widths of 10, 14 and 9 µm.

From left to right, the original pad, the expanded pad and the inset pad.

Join Types
----------

In ``PadCorners(distance=2)``, all four pads use the same 2 µm offset.
Only ``join_type`` changes from one pad to the next.

* ``MITER`` extends the edges until they meet.
* ``ROUND`` joins the edges with a circular arc.
* ``BEVEL`` connects the ends of the offset edges with a straight cut.
* ``SQUARE`` extends the edges before cutting across the corner,
  leaving more material than ``BEVEL``.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M1_DRW


   class PadCorners(fp.PCell):
       distance: float = fp.PositiveFloatParam()

       def build(self):
           insts, elems, ports = super().build()
           pad = fp.el.Rect(width=10, height=10, center=(0, 0), layer=layer)

           # Keep the offset fixed and change only the corner style.
           styles = [fp.JoinType.MITER, fp.JoinType.ROUND,
                     fp.JoinType.BEVEL, fp.JoinType.SQUARE]
           outlines = [pad.buffered(self.distance, join_type=style) for style in styles]

           for i, outline in enumerate(outlines):
               elems += fp.el.Group(outline).translated(18 * i, 0)
           return insts, elems, ports


   result = PadCorners(distance=2)
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/buffer_joins.png
   :width: 680px
   :align: center
   :alt: Miter, round, bevel and square joins from left to right.

The Layout View shows MITER, ROUND, BEVEL and SQUARE from left to
right. The close-ups below use the same scale for each upper-right
corner. Compare the two bottom views. The top edge extends farther
to the right with SQUARE than with BEVEL.

.. grid:: 1 2 2 2
   :gutter: 2

   .. grid-item::

      **MITER**

      .. image:: image/buffer_miter_zoom.png
         :width: 320px
         :align: center
         :alt: Upper-right corner with a MITER join.

   .. grid-item::

      **ROUND**

      .. image:: image/buffer_round_zoom.png
         :width: 320px
         :align: center
         :alt: Upper-right corner with a ROUND join.

   .. grid-item::

      **BEVEL**

      .. image:: image/buffer_bevel_zoom.png
         :width: 320px
         :align: center
         :alt: Upper-right corner with a BEVEL join.

   .. grid-item::

      **SQUARE**

      .. image:: image/buffer_square_zoom.png
         :width: 320px
         :align: center
         :alt: Upper-right corner with a SQUARE join.

Miter Limit
-----------

An acute angle can produce a long spike when the edges extend to meet.
Use ``miter_limit`` with ``MITER`` to control how far the tip extends.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M1_DRW


   class MiterLimits(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           tip = fp.el.Polygon([(0, 0), (10, -1), (10, 1)], layer=layer)

           # Compare the same sharp tip at two limits.
           short = tip.buffered(1, join_type=fp.JoinType.MITER, miter_limit=2)
           long = tip.buffered(1, join_type=fp.JoinType.MITER, miter_limit=12)

           elems += tip
           elems += fp.el.Group(short).translated(0, -6)
           elems += fp.el.Group(long).translated(0, -12)
           return insts, elems, ports


   result = MiterLimits()
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/buffer_miter.png
   :width: 680px
   :align: center
   :alt: Original triangle above two offsets with a clipped tip and a sharp tip.

The top row shows the original polygon. A limit of 2 cuts the tip
short in the middle row. A limit of 12 keeps the sharp tip below it.

.. _buffering-shapes-with-holes:

Buffering a Ring
----------------

Expanding a ring moves its outer edge outward and its inner edge
inward. A 2 µm offset increases the ring width from 5 µm to 9 µm.
An offset of −2 µm leaves a 1 µm wide ring.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M1_DRW


   class RingOffsets(fp.PCell):
       distance: float = fp.PositiveFloatParam()

       def build(self):
           insts, elems, ports = super().build()
           ring = fp.el.Ring(inner_radius=20, outer_radius=25, layer=layer)
           expanded = ring.buffered(self.distance, join_type=fp.JoinType.ROUND)
           inset = ring.buffered(-self.distance, join_type=fp.JoinType.ROUND)
           elems += ring
           elems += fp.el.Group(expanded).translated(60, 0)
           elems += fp.el.Group(inset).translated(120, 0)
           return insts, elems, ports


   result = RingOffsets(distance=2)
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/buffer_ring.png
   :width: 680px
   :align: center
   :alt: Three rings with widths of 5, 9 and 1 µm.

From left to right, the original ring, the expanded ring and the inset ring.

Buffering a Polygon Set
-----------------------

The two pads have a 2 µm gap. Adding 2 µm around each pad makes the
outlines overlap. Buffer the entire set to obtain one continuous
clearance area, or buffer each pad separately to keep both outlines.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M1_DRW


   class PadClearance(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           pad = fp.el.Rect(width=10, height=10, center=(0, 0), layer=layer)
           pads = fp.el.PolygonSet([pad, pad.translated(12, 0)], layer=layer)

           # Offset both pads together, then repeat for each pad separately.
           together = pads.buffered(2)
           separate = fp.el.PolygonSet(
               [p.buffered(2) for p in pads], layer=layer
           )
           print(len(together.polygons), len(separate.polygons))  # 1 2

           elems += fp.el.Group(pads)
           elems += fp.el.Group(together).translated(32, 0)
           elems += fp.el.Group(separate).translated(64, 0)
           return insts, elems, ports


   result = PadClearance(name="pad_pair")
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/buffer_polygon_set.png
   :width: 680px
   :align: center
   :alt: Two separate pads, a single merged offset and two overlapping offsets.

The original pads are on the left. The middle result contains one
polygon. On the right, the two polygons retain their individual
boundaries in the overlap.

**Buffering after subtraction**

The subtraction in ``plate - slot`` returns a polygon set.
With ``SlottedPlate(distance=2)``, ``cut.buffered(self.distance)`` expands
both pieces into the 8 µm slot.
Each edge moves 2 µm, leaving a 4 µm gap. To keep the slot 8 µm wide,
expand the plate first and cut the slot last.

.. image:: image/buffer_after_subtraction.png
   :width: 680px
   :align: center
   :alt: The 8 µm slot narrows to 4 µm after buffering. Cutting it last keeps the gap at 8 µm.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M1_DRW


   class SlottedPlate(fp.PCell):
       distance: float = fp.PositiveFloatParam()

       def build(self):
           insts, elems, ports = super().build()
           plate = fp.el.Rect(width=24, height=16, center=(0, 0), layer=layer)
           slot = fp.el.Rect(width=8, height=24, center=(0, 0), layer=layer)

           # Cut first, then expand both pieces of the polygon set.
           cut = plate - slot
           expanded = cut.buffered(self.distance)

           # Reverse the order to keep the full slot width.
           fixed_gap = plate.buffered(self.distance) - slot

           elems += fp.el.Group(cut)
           elems += fp.el.Group(expanded).translated(36, 0)
           elems += fp.el.Group(fixed_gap).translated(72, 0)
           return insts, elems, ports


   result = SlottedPlate(distance=2)
   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)
