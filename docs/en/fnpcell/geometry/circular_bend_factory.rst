CircularBendFactory
===================

``fp.g.CircularBendFactory`` creates :doc:`CircularBend <circular_bend>`
objects of a fixed radius. Pass the factory to ``fp.g.Path.smooth()`` to
round the corners of a polyline. GPDK uses this pattern in
``example_linked_elec_layers.py`` to smooth electrical routes. The class
definition is in ``fnpcell`` > ``geometry`` > ``circular_bend.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``radius``
     - ``float``
     - ``4``
     - Positive bend radius in layout units.

Call the factory with a nonzero ``central_angle`` in radians to create a
single bend. The call returns the ``CircularBend`` and its radius as a tuple.

Basic Usage
-----------

The example uses the same factory to create a 90-degree bend and to round
the corner of a polyline defined by three waypoints. ``Path.smooth()``
calculates the turn from the adjacent segments and places the bend at the
corner. The two path endpoints stay at ``(0, 0)`` and ``(20, 20)``.

The first figure compares the input polyline with the rounded path. In the
second figure, ``RoundedPath`` uses ``fp.el.Curve`` to draw the same path as a
0.6 µm wide strip on ``FWG_COR``.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import math

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   library = fp.Library()
   factory = fp.g.CircularBendFactory(radius=4)

   # Call the factory directly with an angle in radians
   bend, radius = factory(math.pi / 2)
   print(type(bend).__name__, bend.last_point, radius)

   # Let the path calculate the corner angle and place the bend
   waypoints = [(0, 0), (20, 0), (20, 20)]
   path = fp.g.Path.smooth(waypoints=waypoints, bend_factory=factory)

   # Compare the rounded path with the input polyline
   fig, ax = plt.subplots(num=2, figsize=(6, 5))
   ax.plot(
       *zip(*path.curve_points), color="#2563eb", linewidth=2.5,
       label=f"Smoothed path (radius {radius:g})",
   )
   ax.plot(
       *zip(*waypoints), "--o", color="#64748b", linewidth=1.2,
       markersize=5, markerfacecolor="white", label="Input polyline",
   )
   ax.set(title="Rounding a path with CircularBendFactory",
          xlabel="X", ylabel="Y", aspect="equal")
   ax.grid(alpha=0.25)
   ax.legend(loc="upper left")
   fig.tight_layout()


   class RoundedPath(fp.PCell):
       path: fp.ICurve = fp.CurveParam()
       stroke_width: float = fp.PositiveFloatParam(default=0.6)

       def build(self):
           insts, elems, ports = super().build()
           elems += fp.el.Curve(
               self.path, stroke_width=self.stroke_width, layer=TECH.LAYER.FWG_COR,
           )
           return insts, elems, ports


   device = RoundedPath(name="circular_bend_factory_examples", path=path)
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_circular_bend_factory_points.png
   :alt: The original right-angle polyline overlaid on the path rounded with a radius of 4
   :align: center
   :width: 640px

.. image:: ../image/geo_circular_bend_factory_basic.png
   :alt: Layout preview of the rounded path as a fixed-width element
   :align: center
   :width: 640px

The adjacent segments must have enough room for the chosen radius.
``Path.smooth()`` raises a ``ValueError`` if the bend does not fit between
the waypoints.
