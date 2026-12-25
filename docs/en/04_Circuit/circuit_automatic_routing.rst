Auto Routing
^^^^^^^^^^^^

PhotoCAD Auto Routing connects waveguide ports while avoiding obstacles.
When a detour makes one channel longer than another, Auto Routing can
add length to the shorter channel and match the number of bends.
You can also guide a route through waypoints or specify a target length.

Each side of the layout has four grating couplers on a **127 µm pitch**.
Facing ports are 600 µm apart. The two layouts below use the same
eight couplers and three metal obstacles.

Obstacle Avoidance
------------------

The three rectangles block the upper three channels at different
positions. The bottom channel has a clear path. These excerpts from
the circuit's ``build()`` method route all four channels in one call.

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

Pass the metal rectangles to ``auto_links()`` through ``elems``.
Here, ``obstacle_margin=3`` leaves at least 3 µm between the waveguide
core and the obstacle. The check before ``insts += links`` detects
any connection that the router could only represent as a flyline.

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

.. image:: image/auto_route_obstacle.png
   :class: no-scaled-link preview-image
   :width: 680px
   :align: center
   :alt: Three waveguides avoid staggered obstacles while the bottom waveguide runs straight.

From top to bottom, the waveguides measure 679.381, 659.381, 649.381
and 600.000 µm. The longest route exceeds the shortest by **79.381 µm**.

Length Matching
---------------

Replace ``nets = routes`` with the group below and repeat the same
``auto_links()`` call. ``EqualNets`` allows a length difference of up
to 1 µm and requests the same number of bends at each turn angle.
No target length or intermediate bend positions are needed.

.. code-block:: python

   nets = [EqualNets(
       routes, match_tolerance=1, require_same_bend_count=True,
   )]

.. image:: image/auto_route_pair.png
   :class: no-scaled-link preview-image
   :width: 680px
   :align: center
   :alt: Four matched paths with a U-shaped detour in the bottom channel.

Auto Routing lengthens the three shorter paths, adding a U-shaped
detour to the bottom channel. All four waveguides now have a
centerline length of **679.381 µm** and **four bends**.

.. note::

   If you would like to use Auto Routing in your design, please
   contact us.
