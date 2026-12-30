Auto Routing
^^^^^^^^^^^^

PhotoCAD Auto Routing connects waveguide ports while avoiding obstacles.
It can also match waveguide lengths and bend counts across channels.

Obstacle Avoidance
------------------

In the circuit's ``build()`` method, the first loop creates one ``Net``
for each pair of facing grating coupler ports. The second loop adds
three rectangles to ``elems`` to simulate obstacles in the upper three
channels. The bottom channel has a clear path.

.. code-block:: python

   from routing_core import Net, EqualNets, RouteArea
   from fnpcell_router.auto_link import auto_links, assert_no_flyline_fallbacks

   routes = []
   for y in (-190.5, -63.5, 63.5, 190.5):
       gc = pdk.GratingCoupler(teeth=32)
       left = fp.place(gc.h_mirrored(), "op_0", at=(-300, y))
       right = fp.place(gc, "op_0", at=(300, y))
       insts += left, right
       routes.append(Net((left["op_0"], right["op_0"])))

   for x, y, height in [(-120, 190.5, 90), (110, 63.5, 70), (-60, -63.5, 60)]:
       elems += fp.el.Rect(
           width=80, height=height, center=(x, y), layer=TECH.LAYER.M1_DRW,
       )
   nets = routes

Pass the four connections in ``nets`` and the obstacles in ``elems`` to
``auto_links()``. ``RouteArea`` sets the routing boundary, and
``obstacle_margin=3`` keeps the waveguide core at least 3 µm from
each obstacle.

.. code-block:: python

   wg = TECH.WG.FWG.C.WIRE
   links = auto_links(
       insts=insts, elems=elems, nets=nets,
       route_area=RouteArea((-400, -320), (400, 320)),
       straight_type=wg, bend_factory=wg.BEND_CIRCULAR.updated(radius_eff=10),
       grid_cell_size=5, waveguide_spacing=5, obstacle_margin=3,
       min_straight_between_bends=10,
   )
   assert_no_flyline_fallbacks(links, nets)
   insts += links

Before adding the waveguides to ``insts``, ``assert_no_flyline_fallbacks()``
checks whether the router left any connection as a flyline.

.. image:: image/auto_route_obstacle.png
   :width: 680px
   :align: center
   :alt: Three waveguides avoid staggered obstacles while the bottom waveguide runs straight.

The upper three waveguides detour around the obstacles. The bottom
waveguide runs straight, making it **79.381 µm** shorter than the
longest waveguide.

Length Matching
---------------

To match the waveguide lengths and bend counts, replace ``nets = routes``
with the following ``EqualNets`` group and repeat the same ``auto_links()``
call. ``match_tolerance=1`` allows the waveguide lengths to differ by
up to 1 µm. ``require_same_bend_count=True`` requests the same number
of bends at each bend angle across all four channels.

.. code-block:: python

   nets = [EqualNets(
       routes, match_tolerance=1, require_same_bend_count=True,
   )]

.. image:: image/auto_route_pair.png
   :width: 680px
   :align: center
   :alt: Four matched waveguides with a U-shaped detour in the bottom channel.

Auto Routing lengthens the three shorter waveguides, adding a U-shaped
detour to the bottom channel. All four waveguides now have a
centerline length of **679.381 µm** and **four bends**.

.. note::

   If you would like to use Auto Routing in your design, please
   contact us.
