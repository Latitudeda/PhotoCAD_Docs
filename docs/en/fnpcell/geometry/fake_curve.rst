FakeCurve
=========

Use ``fp.g.FakeCurve`` to supply the known centerline length of a fixed
waveguide bend to PhotoCAD's routing API. GPDK's ``FixedBendEuler90`` returns
a ``FakeCurve`` from its ``raw_curve`` property. The two optical ports provide
the endpoint positions and directions. When a route uses the bend, PhotoCAD
includes its ``fake_curve_length`` in the reported path length.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 22 18 60

   * - Parameter
     - Type
     - Description
   * - ``start``
     - ``IRay``
     - Start position and outward direction. Pass a port or an oriented
       waypoint.
   * - ``end``
     - ``IRay``
     - End position and outward direction.
   * - ``fake_curve_length``
     - ``float``
     - Known curve length in layout units. It must be positive and long enough
       to meet the endpoint constraints.
   * - ``transform``
     - ``Affine2D``
     - Transforms the endpoint positions and directions. Defaults to the
       identity transform.
   * - ``on_grid``
     - ``bool``
     - Snaps the endpoint positions to the export grid when generating sample
       points. Defaults to ``False``.

``end_rays`` returns the endpoint rays, and ``curve_length`` gives the
supplied length. ``curve_points``, ``sample_at``, and ``split_at`` work with
the proxy path.

Basic Usage
-----------

``FixedEulerBend.raw_curve`` supplies the length of the bend loaded from
GPDK. Inside ``FixedBendRoute.build()``, ``fp.LinkBetween`` connects two straight
waveguides through that bend. Add the link to ``insts`` under the name
``"route"`` so you can retrieve it with ``device.get()`` after construction.

Read ``path_components`` for the individual segments and ``path_length``
for the total. Save the example as a Python script to preview
the layout and export a GDS file to the ``local`` folder next to the script.

.. code-block:: python

   import math
   from pathlib import Path

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.components.bend import fixed_bend_euler_90
   from gpdk.technology import get_technology

   TECH = get_technology()
   waveguide_type = TECH.WG.FWG.C.WIRE
   bend_source = Path(fixed_bend_euler_90.__file__)


   # Supply the known length of the fixed GDS bend
   class FixedEulerBend(fp.IWaveguideLike, fp.JsonCell[fp.IOwnedPort], locked=True, black_box=True):
       json_path: fp.StrPath = bend_source.with_suffix(".json")
       library_path: fp.StrPath = bend_source.with_suffix(".gds")

       @property
       def raw_curve(self):
           return fp.g.FakeCurve(
               self.cell["op_0"],
               self.cell["op_1"],
               fake_curve_length=16.828579272040376,
           )


   fixed_bend = FixedEulerBend()


   # Use the fixed bend when the route turns by 90 degrees
   def bend_factory(central_angle):
       if not math.isclose(abs(central_angle), math.pi / 2):
           raise NotImplementedError("Only 90-degree bends are supported")
       bend = fixed_bend if central_angle > 0 else fixed_bend.v_mirrored()
       return bend, 10, ("op_0", "op_1")


   class FixedBendRoute(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           start = fp.Port(
               name="start", position=(0, 0), degrees=0, waveguide_type=waveguide_type,
           )
           end = fp.Port(
               name="end", position=(40, 40), degrees=-90, waveguide_type=waveguide_type,
           )
           route = fp.LinkBetween(
               start, end, straight_type=waveguide_type, bend_factory=bend_factory,
           )
           insts += route, "route"
           ports += route.ports
           return insts, elems, ports


   device = FixedBendRoute()
   route = device.get("route", fp.WaveguideBetween)

   # Report the segment lengths and the total path length
   for segment in route.path_components:
       print(f"{type(segment).__name__}: {segment.curve_length:.6f} um")
   print(f"Total path length: {route.path_length:.6f} um")

   # Export and preview the measured route on its own
   output_file = TECH.OUTPUT.local_output_file(__file__)
   library = fp.Library()
   library += route
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

The output shows how the fixed bend contributes to the total.

.. code-block:: text

   Straight: 30.000000 um
   FixedEulerBend: 16.828579 um
   Straight: 30.000000 um
   Total path length: 76.828579 um

As a check, set ``fake_curve_length`` to ``20`` and rerun the script. The
reported total becomes 80 µm. Both runs use the same fixed GDS layout.

.. image:: ../image/geo_fake_curve_basic.png
   :alt: L-shaped route with two straight sections and a fixed Euler bend, each labeled with its length
   :align: center
   :width: 640px
