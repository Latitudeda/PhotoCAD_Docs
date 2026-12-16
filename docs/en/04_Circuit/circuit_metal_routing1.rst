Link Electrical Pad
=======================

Metal routing in PhotoCAD allows electrical pads and pins to be connected using automatically generated metal lines. Users can customize the routing path, metal layer, line width, corner geometry, and via locations.

The main routing interface is ``fp.LinkBetween``, which connects two terminals. For multiple connections, ``fp.create_links`` can be used to generate several metal routes in one operation. Reusable routing configurations can also be defined through ``metal_line_linker`` or ``TECH.LINKER``.

Basic Metal Routing
-------------------------------

The following example demonstrates how to connect two electrical terminals using ``fp.create_links``.

.. code-block:: python

    class LinkedElec(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            TECH = get_technology()

            rm1 = pdk.RingFilter(waveguide_type=TECH.WG.FWG.C.WIRE)
            rm2 = pdk.RingFilter(waveguide_type=TECH.WG.FWG.C.WIRE)

            rm1 = rm1.translated(-200, 100)
            insts += rm1, "rm1"
            rm2 = rm2.translated(200, 100)
            insts += rm2, "rm2"

            MT_2 = TECH.METAL.MT.W10.updated(line_width=2)
            MT_4 = TECH.METAL.MT.W10.updated(line_width=4)
            M2_4 = TECH.METAL.M2.W10.updated(line_width=4)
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

            insts += links

            return insts, elems, ports

.. image:: image/metal_1.png

Parameters and testing descriptions
------------------------------------------
Call ``pdk.RingFilter`` to generate a ``RingFilter`` with two default structure parameters, specifying the waveguide type as ``TECH.WG.FWG.C.WIRE``; then use ``.translated`` command to place the two devices at (-200,100) and (200,100).

::

        rm1 = pdk.RingFilter(waveguide_type=TECH.WG.FWG.C.WIRE)
        rm2 = pdk.RingFilter(waveguide_type=TECH.WG.FWG.C.WIRE)

        rm1 = rm1.translated(-200, 100)
        rm2 = rm2.translated(200, 100)

We change ``rm1 = rm1.translated(-200, 100)`` to ``rm1 = rm1.translated(-100, 200)`` and run it to get the following layout. As you can see from the figure below, despite the change in the position of the left device, PhotoCAD is still able to connect the wiring automatically due to its powerful auto-routing feature.

.. image:: image/metal_2.png

Connections
-----------------

The lower code section is responsible for how the devices are connected to each other.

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

In this example, three electrical connections are generated between the two RingFilter devices.

* ``metal_line_linker`` defines the default metal routing configuration used by ``create_links``.

* ``specs`` contains the individual connection specifications.

* The ``>>`` operator provides a concise way to connect two terminals through specified waypoints.

* ``fp.LinkBetween`` can be used when an individual connection requires additional routing parameters.

The third connection explicitly defines its routing path and metal line types, while the first two use waypoint-based routing.

Path control
~~~~~~~~~~~~~~~~

The  ``path_control`` parameter allows users to guide the routing path by specifying intermediate waypoints or directional constraints. The ``path_control`` for metal wire links works in the same way as that for waveguide routing. For details, see the **Path Control** section in the waveguide routing: :ref:`Path Control <path_control>`

.. image:: image/metal_3.png

Metal Line Type and Layer Switching
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``metal_line_type`` parameter specifies the metal line type used along a routing path. It can be assigned a single metal line type or a sequence of (distance, metal_line_type) pairs to define different metal line types at different positions along the route.

During the connection, we change the type of metal wire with the following command.

::

		metal_line_type=[(0, MT_4), (10, M2_4), (-30, MT_4)]

In this configuration:

* (0, MT_4) specifies the metal line type at the beginning of the route is ``MT_4``.
* (10, M2_4) specifies a change to ``M2_4`` at a position 10 units from the start.
* (-30, MT_4) specifies a change to ``MT_4`` at a position 30 units backward from the end.

Positive distance values are measured from the start of the routing path, while negative values are measured backward from the end.

Therefore, the first 10 μm of the route uses ``MT_4``, the section between the 10 μm position from the left terminal and the 30 μm position from the right terminal uses ``M2_4``, and the final 30 μm uses ``MT_4``.

This approach allows different metal line types and layers to be used along a single connection. It is particularly useful when a route needs to pass through different metal layers or use different line widths in different sections.

.. image:: image/metal_4.png


