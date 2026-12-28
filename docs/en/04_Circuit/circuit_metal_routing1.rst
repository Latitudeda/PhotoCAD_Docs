Metal Routing
=======================

Metal routing in PhotoCAD allows electrical pads and pins to be connected using automatically generated metal lines. Users can customize the routing path, metal layer, line width, corner geometry, and via locations.

The main routing interface is ``fp.LinkBetween``, which connects two terminals. For multiple connections, ``fp.create_links`` can be used to generate several metal routes in one operation. Reusable routing configurations can also be defined through ``metal_line_linker`` or ``TECH.LINKER``.

Each routing capability is described in its own section below. Complete runnable examples are available in ``gpdk/examples``:

* ``example_linked_elec.py`` -- basic routing, path control, layer switching
* ``example_linked_elec2.py`` -- corner fitting, distance constraints, custom line styles, reusable linkers
* ``example_linked_elec3.py`` -- via placement

Link Electrical Pad
-------------------------------

The following example from ``example_linked_elec.py`` connects electrical terminals on two ``RingFilter`` instances using ``fp.create_links``.

.. image:: image/metal_1.png

Automatic Routing
~~~~~~~~~~~~~~~~~~~~~~~

Call ``pdk.RingFilter`` to generate a ``RingFilter`` with two default structure parameters, specifying the waveguide type as ``TECH.WG.FWG.C.WIRE``; then use ``.translated`` command to place the two devices at (-200,100) and (200,100).

::

        rm1 = pdk.RingFilter(waveguide_type=TECH.WG.FWG.C.WIRE)
        rm2 = pdk.RingFilter(waveguide_type=TECH.WG.FWG.C.WIRE)

        rm1 = rm1.translated(-200, 100)
        rm2 = rm2.translated(200, 100)

We change ``rm1 = rm1.translated(-200, 100)`` to ``rm1 = rm1.translated(-100, 200)`` and run it to get the following layout. As you can see from the figure below, despite the change in the position of the left device, PhotoCAD is still able to connect the wiring automatically due to its powerful auto-routing feature.

.. image:: image/metal_2.png

Defining connections
~~~~~~~~~~~~~~~~~~~~~~~~

The lower code section is responsible for how the devices are connected to each other by using ``fp.create_links``.

.. code-block:: python

            to = fp.Waypoint
            links = fp.create_links(
                metal_line_linker=fp.partial(
                    fp.MetalLineBetween,
                    metal_line_type=MT_2,
                    min_distance=20,
                ),
                specs=[
                    rm1["op_3"] >> to(0, 150, -90) >> rm2["op_0"],
                    rm1["ep_1"] >> to(0, -10, -90) >> rm2["ep_0"],
                    fp.LinkBetween(
                        rm1["ep_0"],
                        rm2["ep_1"],
                        start_distance=40,
                        path_control=[fp.until_y(50), fp.until_x(-20), fp.until_y(-30)],
                        metal_line_type=[(0, MT_4), (10, M2_4), (-30, MT_4)],
                    ),
                ],
            )

``fp.create_links`` can generate multiple connections in a single call. The ``specs`` parameter accepts a list of connection specifications, with each item defining one connection.

The ``metal_line_linker`` argument provides shared default settings for the metal routes created by ``fp.create_links``. In this example, it sets ``MT_2`` as the default metal line type and sets ``min_distance`` to 20. Individual connections can override these settings through ``fp.LinkBetween``.

A connection can be defined using the ``>>`` operator or ``fp.LinkBetween``. The ``>>`` operator provides a concise way to connect pins through intermediate waypoints. Use ``fp.LinkBetween`` when individual routing parameters need to be specified.

Metal Line Switching
---------------------------

The ``metal_line_type`` parameter specifies the metal line type used along a routing path. It can be assigned a single metal line type or a sequence of ``(distance, metal_line_type)`` pairs to define different metal line types at different positions along the route.

Positive distance values are measured from the start of the routing path, while negative values are measured backward from the end. A distance of 0 specifies the initial metal line type. During the connection, we change the type of metal wire with the following command.

::

		metal_line_type=[(0, MT_4), (10, M2_4), (-30, MT_4)]

+-----------------+--------------------------------------------------+
| Configuration   | Description                                      |
+=================+==================================================+
| ``(0, MT_4)``   | Starts the route with ``MT_4``.                  |
+-----------------+--------------------------------------------------+
| ``(10, M2_4)``  | Switches to ``M2_4`` at 10 μm from the start.    |
+-----------------+--------------------------------------------------+
| ``(-30, MT_4)`` | Switches back to ``MT_4`` at 30 μm from the end. |
+-----------------+--------------------------------------------------+

Therefore, the first 10 μm of the route uses ``MT_4``, the section between the 10 μm position from the left terminal and the 30 μm position from the right terminal uses ``M2_4``, and the final 30 μm uses ``MT_4``. When the metal layer changes, the vias configured by ``auto_vias.py`` are used at the positions where the metal line switches layers.

This approach allows different metal line types and layers to be used along a single connection. It is particularly useful when a route needs to pass through different metal layers or use different line widths in different sections.

.. image:: image/metal_4.png

Vias
-------------

When a metal route crosses from one metal layer to another, vias must be placed at the transition point. PhotoCAD provides two ways to handle this during metal routing:

* Preset automatic via rules in ``technology/auto_vias.py``: the router inserts the matching via automatically whenever a route switches metal layers.
* Place ``Vias`` components explicitly with ``fp.ViaWaypoint``: create ``Vias`` instances before routing and drop them onto the routing path at the positions where the layer transition should happen.

auto_vias.py
~~~~~~~~~~~~~~~

The PDK defines automatic via and metal-width transition rules in ``auto_vias.py``. When a metal route changes layers, PhotoCAD searches for a matching rule based on the metal line types before and after the transition.

The following layer transitions are registered in gpdk.

+-----------------+--------------------------------------+
| Metal layers    | Via configuration                    |
+=================+======================================+
| ``MT`` → ``M2`` | ``VIA2``                             |
+-----------------+--------------------------------------+
| ``M2`` → ``M1`` | ``VIA1``                             |
+-----------------+--------------------------------------+
| ``MT`` → ``M1`` | ``VIA2`` and ``VIA1`` through ``M2`` |
+-----------------+--------------------------------------+

The available transitions depend on the metal line types and rules registered in the PDK. For more details, see :ref:`technology-via`.

Custom Vias with ``fp.ViaWaypoint``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Via instances can be created and positioned independently before being used in a metal routing. In ``example_linked_elec3.py``, vias are created using the custom ``Vias`` component from ``gpdk/components/via/vias.py`` and positioned with ``rotated()`` and ``translated()``.

.. code-block:: python

        vias_1 = pdk.Vias(height=40, top_enclosed=0, bottom_enclosed=0).rotated(degrees=90).translated(-110, 270)
        vias_2 = pdk.Vias(height=40, top_enclosed=0, bottom_enclosed=0).rotated(degrees=90).translated(20, 270)
        vias_3 = pdk.Vias(height=40, top_enclosed=0, bottom_enclosed=0).rotated(degrees=90).translated(560, 270)
        vias_4 = pdk.Vias(height=40, top_enclosed=0, bottom_enclosed=0).translated(2070, 645)
        via_waypoints = [vias_1, vias_2, vias_3, vias_4]
        insts += via_waypoints

The positioned via instances can then be referenced in ``path_control`` using ``fp.ViaWaypoint``. Multiple via waypoints can be specified in one routing pat. The parameters of ``fp.ViaWaypoint`` are:

    * ``via``: The previously created and positioned via instance.
    * ``metal_line_type``: The metal line type associated with the via waypoint.
    * ``extension``: Specifies the extension at the via waypoint.

The following example shows how to use ``fp.ViaWaypoint`` in metal routing.

.. code-block:: python

        links = fp.create_links(
            metal_line_linker=fp.partial(
                fp.MetalLineBetween,
                min_distance=10,
                start_distance=80,
                end_distance=80,
            ),
            specs=[
                # top
                fp.LinkBetween(
                    start_pads_0[0][MT].with_orientation(degrees=90).with_metal_line_type(M2_40),
                    end_pads_t0[0][MT].with_orientation(degrees=180),
                    path_control=[fp.ViaWaypoint(vias_1, MT_40, extension=(vias_1.width / 2, vias_1.width / 2)), to(400, 1840, 0), to(500, 1940, 90)],
                    min_distance=40,
                    # metal_line_type=[(300, MT_40)],
                ),
                fp.LinkBetween(
                    start_pads_0[1][MT].with_orientation(degrees=90).with_metal_line_type(M2_40),
                    end_pads_t0[2][MT].with_orientation(degrees=180),
                    path_control=[fp.ViaWaypoint(vias_2, MT_40, extension=vias_2.width / 2), to(600, 1720, 0), to(700, 1820, 90)],
                    min_distance=20,
                    # metal_line_type=[(300, MT_40)],
                ),
                # center
                # bottom
                fp.LinkBetween(
                    start_pads_0[3][MT].with_orientation(degrees=90).with_metal_line_type(M2_40),
                    end_pads_b0[2][MT].with_orientation(degrees=180),
                    path_control=[
                        fp.ViaWaypoint(vias_3, MT_40, extension=vias_3.width / 2),
                        fp.ViaWaypoint(vias_4, M2_40, extension=vias_4.width / 2),
                    ],
                    # metal_line_type=[(0, M2_40), (300, MT_40), (-200, M2_40)],
                ),
            ],
        )
        insts += links

This approach allows users to define the via locations and their associated metal line types explicitly. The via instances must be created and added to the layout before they are referenced by ``fp.ViaWaypoint``.

.. image:: image/metal_2_5.png

Port Configuration
----------------------

The terminal orientation and metal line type can be configured using ``with_orientation()`` and ``with_metal_line_type()``, respectively. ``with_orientation()`` specifies the direction in which the metal line extends outward from the pin. The pin orientation affects how the routing path starts and ends. ``with_metal_line_type()`` specifies the metal line type associated with the pin for routing.

For example, the start ports in the code are assigned an orientation of 90 degrees (the positive y-direction) and the metal line type ``M2_40``, while the end ports are assigned an orientation of 180 degrees (negative x-direction).

.. code-block:: python

        start_pads_0[0][MT].with_orientation(degrees=90).with_metal_line_type(M2_40)
        end_pads_t0[0][MT].with_orientation(degrees=180),

Routing Path Control
---------------------

Metal routing in PhotoCAD allows for manual control of the routing path.

``path_control``
~~~~~~~~~~~~~~~~~~~~~

The  ``path_control`` parameter of ``fp.LinkBetween`` allows users to guide the routing path by specifying intermediate waypoints or directional constraints. Use ``fp.Waypoint`` to specify a position and direction. Use ``fp.until_x()`` and ``fp.until_y()`` to guide the route through specified x- or y-coordinates. Multiple path controls are applied in the order in which they are defined.

The ``path_control`` for metal wire links works in the same way as that for waveguide routing. For more details, see the **Path Control** section in the waveguide routing: :ref:`Path Control <path_control>`.

.. code-block:: python

        path_control=[fp.until_y(50), fp.until_x(-20), fp.until_y(-30)],

.. image:: image/metal_3.png

Routing Distance Constraints
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``min_distance``, ``start_distance``, and ``end_distance`` parameters control the minimum straight distances reserved for routing turns. These parameters can be specified through ``metal_line_linker`` or set individually in ``fp.LinkBetween``.

* min_distance: Specifies the default minimum straight distance before a turn.
* start_distance: Specifies the minimum straight distance from the start pin to the first turn.
* end_distance: Specifies the minimum straight distance from the last turn to the end pin.

.. code-block:: python

        pad_s = pdk.BondPad(pad_width=60, pad_height=60).translated(0, -950)
        pad_e = pdk.BondPad(pad_width=60, pad_height=60).translated(-100, -800)
        insts += pad_s, pad_e
        insts += fp.LinkBetween(
            pad_s["ep_0"].with_orientation(degrees=0),
            pad_e["ep_0"].with_orientation(degrees=180),
            metal_line_type=MT.W20, min_distance=50,
        )

        pad_s = pdk.BondPad(pad_width=60, pad_height=60).translated(700, -950)
        pad_e = pdk.BondPad(pad_width=60, pad_height=60).translated(600, -800)
        insts += pad_s, pad_e
        insts += fp.LinkBetween(
            pad_s["ep_0"].with_orientation(degrees=0),
            pad_e["ep_0"].with_orientation(degrees=180),
            metal_line_type=MT.W20, min_distance=50, end_distance=200,
        )

        pad_s = pdk.BondPad(pad_width=60, pad_height=60).translated(700, -1400)
        pad_e = pdk.BondPad(pad_width=60, pad_height=60).translated(600, -1250)
        insts += pad_s, pad_e
        insts += fp.LinkBetween(
            pad_s["ep_0"].with_orientation(degrees=0),
            pad_e["ep_0"].with_orientation(degrees=180),
            metal_line_type=MT.W20, min_distance=50, start_distance=200,
        )

        pad_s = pdk.BondPad(pad_width=60, pad_height=60).translated(0, -1400)
        pad_e = pdk.BondPad(pad_width=60, pad_height=60).translated(-100, -1250)
        insts += pad_s, pad_e
        insts += fp.LinkBetween(
            pad_s["ep_0"].with_orientation(degrees=0),
            pad_e["ep_0"].with_orientation(degrees=180),
            metal_line_type=MT.W20, min_distance=150,
        )

.. image:: image/metal_2_3.png

Metal Routing Rules
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When generating a metal routing path, PhotoCAD determines the minimum straight distance required before and after each turn. This distance affects the position of the turns and the overall routing path, especially when the metal line width is large or the available routing space is limited.

The ``METAL_ROUTING`` parameter provides two routing rules for determining the default minimum straight distance. It is defined in ``auto_link.py`` under ``gpdk/technology/`` and can be accessed through ``TECH.LINK.METAL_ROUTING``.

Two metal routing rules are available:

* ``METAL_ROUTING = 1``: Uses a fixed bend radius and a minimum straight distance of 0.01 μm, regardless of the metal line width.
* ``METAL_ROUTING = 2``: Uses a bend radius of zero to generate right angle corners. The minimum straight distance reserved before and after each turn is determined by the metal line width.

For example, when the metal line width is 20 μm, ``METAL_ROUTING = 2`` reserves a minimum straight distance of 10 μm before and after each turn. This allows the routing path to adapt to different metal line widths.

.. note::

    For both routing rules, ensure that the start and end pins are correctly oriented and that sufficient space is available for routing. Improper pin orientations or insufficient routing space may result in unexpected routing paths or routing failures.

.. _fitting_function:

Corner Geometry
---------------------

The ``fitting_function`` parameter controls the corner geometry of metal routing paths. It is defined in ``fitting_function.py`` under ``gpdk/technology/``. The example demonstrate two available fitting functions: ``STUBBED`` and ``SMOOTH_CIRCULAR``.

    **STUBBED**: generates a stubbed path according to stub_width and stub_right_angle.

    **SMOOTH_CIRCULAR**: generates a smooth path by replacing the corners of the waypoint polyline with circular bends. The bend radius is specified by radius.

+---------------------------------------------+----------------------------------------------------------------------+
| Configuration                               | Description                                                          |
+=============================================+======================================================================+
| ``None``                                    | Uses the routing path without an additional corner fitting function. |
+---------------------------------------------+----------------------------------------------------------------------+
| ``STUBBED`` with ``stub_right_angle=False`` | Preserves right-angle corners.                                       |
+---------------------------------------------+----------------------------------------------------------------------+
| ``STUBBED`` with ``stub_right_angle=True``  | Makes the corner a ``45°`` angle of the specified ``stub_width``.    |
+---------------------------------------------+----------------------------------------------------------------------+
| ``SMOOTH_CIRCULAR``                         | Replaces corners with circular bends of the specified radius.        |
+---------------------------------------------+----------------------------------------------------------------------+

The ``fitting_function`` can be configured globally through ``metal_line_linker`` of ``fp.create_links`` or ``fp.Linked``, or specified individually in an ``fp.LinkBetween`` instance. Therefore, an individual link can use a different corner fitting from the default configuration.

We can modify the original script of ``example_linked_elec2.py`` to obtain the code below, run it and check the corners in the generated layout.

.. code-block:: python

        # fitting_function_80 = None
        # fitting_function_20 = None
        fitting_function_80F = TECH.FITTING_FUNCTION.STUBBED(stub_width=80, stub_right_angle=False)
        fitting_function_80T = TECH.FITTING_FUNCTION.STUBBED(stub_width=80, stub_right_angle=True)
        fitting_function_80 = TECH.FITTING_FUNCTION.SMOOTH_CIRCULAR(radius=80)
        fitting_function_20 = TECH.FITTING_FUNCTION.SMOOTH_CIRCULAR(radius=20)
        links = fp.create_links(
            metal_line_linker=fp.partial(
                fp.MetalLineBetween,
                min_distance=10,
                start_distance=80,
                end_distance=80,
                fitting_function=fitting_function_80,
            ),
            specs=[
                # top
                fp.LinkBetween(
                    start_pads_0[0][MT].with_orientation(degrees=90),
                    end_pads_t0[0][MT].with_orientation(degrees=180),
                    # path_control=[to(400, 1840, 0), to(500, 1940, 90)],
                    path_control=[fp.until_y(1840), fp.until_x(500)],
                    min_distance=40,
                    metal_line_type=[(0, M2_40), (300, MT_40)],
                    fitting_function=fitting_function_80F,
                ),
                fp.LinkBetween(
                    start_pads_1[0][MT].with_orientation(degrees=90),
                    end_pads_t0[1][MT].with_orientation(degrees=180),
                    path_control=[to(500, 1780, 0), to(600, 1880, 90)],
                    min_distance=20,
                    metal_line_type=[(0, MT_20)],
                    fitting_function=fitting_function_80T,
                ),
                fp.LinkBetween(
                    start_pads_0[1][MT].with_orientation(degrees=90),
                    end_pads_t0[2][MT].with_orientation(degrees=180),
                    path_control=[to(600, 1720, 0), to(700, 1820, 90)],
                    min_distance=20,
                    metal_line_type=[(0, M2_40), (300, MT_40)],
                    fitting_function=fitting_function_20,
                ),
                fp.LinkBetween(
                    start_pads_1[1][MT].with_orientation(degrees=90),
                    end_pads_t0[3][MT].with_orientation(degrees=180),
                    path_control=[to(700, 1680, 0), to(800, 1780, 90)],
                    min_distance=20,
                    metal_line_type=[(0, MT_20)],
                ),
                ...
            ],
        )
        insts += links

.. image:: image/metal_2_2.png

Custom Metal Line Types (Cracked and Slotted)
--------------------------------------------------

A metal line type defines the metal layer, line width, and drawing style of a metal line. In gpdk, metal line types are defined under ``gpdk/technology/metal``. For more details, see :ref:`Metal <technology-metal>`.

Metal line types can be specified in three ways:

* Predefined metal line types can be accessed directly through ``TECH.METAL``. For example, ``TECH.METAL.MT.W20`` defines a metal line on the ``MT`` layer with a width of 20 μm.
* Custom metal line types can be created by specifying ``line_width`` and ``paint``. The resulting type can be assigned to a variable and reused in multiple connections.
* A metal line type can also be configured and applied directly to a curve through ``fp.g.Polyline``. This allows metal geometries to be created along a specified path without defining a connection between two pins.

The following example demonstrates the second and third configuration levels:

.. code-block:: python

        M2_80 = TECH.METAL.M2(line_width=80, paint=Cracked(max_width=35, spacing=5, crack_layer=TECH.LAYER.M2_DUMB, reserved_ends=(20, 0), reserved_corner=50))
        MT_80 = TECH.METAL.MT(line_width=80, paint=Cracked(max_width=35, spacing=5, reserved_ends=(20, 0), reserved_corner=50))

        insts += TECH.METAL.MT(line_width=80, paint=Slotted(slot_layer=TECH.LAYER.PAYLOAD_NOTE))(fp.g.Polyline([(400, 1500), (800, 1500), (1100, 1800), (1800, 1800)]))
        insts += TECH.METAL.MT(line_width=80, paint=Slotted())(fp.g.Polyline([(400, 1300), (800, 1300), (1100, 1600), (1800, 1600)]))

The ``paint`` parameter controls how a metal line is drawn. In ``gpdk/technology/metal/types.py``, ``Cracked`` and ``Slotted`` provide two methods for creating patterns in wide metal lines.

``Cracked`` divides a wide metal line into narrower parallel strips separated by gaps. The maximum strip width and the spacing between adjacent strips can be configured. ``Slotted`` creates slots within a metal line. The width, length, spacing, and staggered arrangement of the slots can be configured.

.. image:: image/metal_2_4.png

Reusable Metal Linkers
-------------------------

Frequently used metal routing configurations can be defined as reusable linkers in the PDK. These linkers allow the same routing settings to be applied to multiple connections without repeatedly specifying the corresponding parameters.

In gpdk, reusable metal linkers are defined in ``gpdk/technology/linker.py`` and accessed through ``TECH.LINKER``.

For example, ``TECH.LINKER.MT80`` uses ``TECH.METAL.MT.W80`` as its predefined metal line type.

.. code-block:: python

            TECH.LINKER.MT80(
                start=start_pads_1[2][fp.IOwnedPin, MT].with_orientation(degrees=90),
                end=end_pads_c0[0][fp.IOwnedPin, MT].with_orientation(degrees=180),)

The metal line type and routing parameters are already configured in the PDK, so users can apply the predefined configuration by specifying the start and end ports.

.. note::

    #. Ensure sufficient space for ``min_distance``, ``start_distance``, and ``end_distance`` constraints. Insufficient space may prevent the routing constraints from being satisfied.
    #. Even if the start and end coordinates are correct, improper port orientations may result in unexpected routing paths or routing failures. When using ``with_orientation()``, set the orientation according to the desired direction for the metal line to enter or exit the port.
    #. Ensure that intermediate waypoints in ``path_control`` are properly positioned, with sufficient space between adjacent waypoints for bends.
    #. After generating the links, inspect the resulting metal geometry and via locations. Check for unexpected turns, incorrect port connections, insufficient spacing, and unintended overlaps with other layout elements.
