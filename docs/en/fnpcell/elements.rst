.. _api-elements:

Elements
========

A polygon is a layout element with a shape and a layer. For example,
``fp.g.Rect`` defines a rectangular shape without a layer. Pass it to
``fp.el.Polygon`` with a layer to create a polygon you can export to GDS.
You can also create the rectangle directly with ``fp.el.Rect``.

In each example, the ``build()`` method of an ``fp.PCell`` adds the elements to
``elems``. Pass an instance of the class to ``fp.plot()`` to see them together.

The element constructors listed here accept ``properties`` as an optional
iterable of ``fp.Property`` objects. See the :doc:`Rect example <elem_rect>`
for element metadata.

.. toctree::
   :maxdepth: 1

   elem_arc
   elem_rect
   elem_circle
   elem_curve
   elem_curve_paint
   elem_polygon
   elem_ring
   elem_regular_polygon
   elem_line
   elem_label
   elem_polyline
   elem_elliptical_ring
   elem_elliptical_arc
   elem_text
