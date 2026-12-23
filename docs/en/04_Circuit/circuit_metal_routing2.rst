Advanced Metal Routing
=======================

In addition to basic metal connections, PhotoCAD provides several options for handling more complex routing requirements, including corner fitting, routing distance constraints, custom metal line styles, via placement, and reusable metal linkers. These features can be combined to create metal routing paths with different geometries and metal layer configurations.

Take ``example_linked_elec2.py`` under ``gpdk/examples/`` as an example. There are a large number of BondPads in the entire layout, but they all consist of two sizes of Bond Pads: ``pad_w`` and ``pad``.

::

    	pad_w = pdk.BondPad(pad_width=120, pad_height=60)
    	pad = pdk.BondPad(pad_width=60, pad_height=60)

The following calls to ``pad_w`` and ``pad`` are made multiple times to generate the BondPad group, and the following comments within the code explain what each part does.

.. code-block:: python

        # Create the first set of starting pads
        start_pads_0 = [
            pad_w.translated(-110, -30),
            pad_w.translated(20, -30),
            pad_w.translated(260, -30),
            pad.translated(560, -30),
            pad_w.translated(660, -30),
            pad.translated(760, -30),
            pad.translated(830, -30),
            pad.translated(900, -30),
            pad.translated(970, -30),]
        # Create the second set of starting pads
        start_pads_1 = [
            pad.translated(-70, 120),
            pad.translated(60, 120),
            pad_w.translated(170, 120),
            pad_w.translated(360, 120),
            pad_w.translated(490, 120),
            pad.translated(600, 120),
            pad.translated(720, 120),
            pad.translated(780, 120),
            pad.translated(850, 120),
            pad.translated(920, 120),
            pad.translated(990, 120),]
        # Create pads for the middle part of the layout
        end_pads_c0 = [
            # center
            pad_w.translated(1220, 1200),
            pad_w.translated(1680, 1200),]
        # Create pads for the top part of the layout
        end_pads_t0 = [
            # top
            pad.translated(2200, 2210),
            pad.translated(2200, 2140),
            pad.translated(2200, 2070),
            pad.translated(2200, 2000),]
        # Create pads for the bottom part of the layout
        end_pads_b0 = [
            # bottom
            pad_w.rotated(degrees=90).translated(2340, 840),
            pad_w.rotated(degrees=90).translated(2200, 740),
            pad.translated(2270, 645),
            pad.translated(2200, 610),
            pad.translated(2270, 575),
            pad.translated(2200, 540),
            pad.translated(2270, 505),
            pad.translated(2340, 470),
            pad.translated(2410, 435),
            pad.translated(2480, 400),
            pad.translated(2270, 365),
            pad.translated(2340, 330),
            pad.translated(2410, 295),
            pad.translated(2480, 260),]

.. dropdown:: Show Complete Code

    .. code-block:: python

        from gpdk.technology.metal.types import Slotted
        from dataclasses import dataclass

        import fnpcell.all as fp
        from gpdk import all as pdk
        from gpdk.technology import get_technology
        from gpdk.technology.metal.types import Cracked

        @dataclass(frozen=True)
        class CircularBendFactory:
            radius: float = 80

            def __call__(self, central_angle: float):
                bend = fp.g.CircularBend(radius=self.radius, radians=central_angle)
                return bend, self.radius


        class LinkedElec2(fp.PCell):
            def build(self):
                insts, elems, ports = super().build()
                TECH = get_technology()
                pad_w = pdk.BondPad(pad_width=120, pad_height=60)
                pad = pdk.BondPad(pad_width=60, pad_height=60)
                start_pads_0 = [
                    pad_w.translated(-110, -30),
                    pad_w.translated(20, -30),
                    pad_w.translated(260, -30),
                    pad.translated(560, -30),
                    pad_w.translated(660, -30),
                    pad.translated(760, -30),
                    pad.translated(830, -30),
                    pad.translated(900, -30),
                    pad.translated(970, -30),
                ]
                start_pads_1 = [
                    pad.translated(-70, 120),
                    pad.translated(60, 120),
                    pad_w.translated(170, 120),
                    pad_w.translated(360, 120),
                    pad_w.translated(490, 120),
                    pad.translated(600, 120),
                    pad.translated(720, 120),
                    pad.translated(780, 120),
                    pad.translated(850, 120),
                    pad.translated(920, 120),
                    pad.translated(990, 120),
                ]

                end_pads_c0 = [
                    # center
                    pad_w.translated(1220, 1200),
                    pad_w.translated(1680, 1200),
                ]

                end_pads_t0 = [
                    # top
                    pad.translated(2200, 2210),
                    pad.translated(2200, 2140),
                    pad.translated(2200, 2070),
                    pad.translated(2200, 2000),
                ]

                end_pads_b0 = [
                    # bottom
                    pad_w.rotated(degrees=90).translated(2340, 840),
                    pad_w.rotated(degrees=90).translated(2200, 740),
                    pad.translated(2270, 645),
                    pad.translated(2200, 610),
                    pad.translated(2270, 575),
                    pad.translated(2200, 540),
                    pad.translated(2270, 505),
                    pad.translated(2340, 470),
                    pad.translated(2410, 435),
                    pad.translated(2480, 400),
                    pad.translated(2270, 365),
                    pad.translated(2340, 330),
                    pad.translated(2410, 295),
                    pad.translated(2480, 260),
                ]

                to = fp.Waypoint
                MT = "ep_0"
                M2_20 = TECH.METAL.M2.W20
                MT_20 = TECH.METAL.MT.W20
                M2_40 = TECH.METAL.M2.W40
                MT_40 = TECH.METAL.MT.W40
                M2_80 = TECH.METAL.M2(line_width=80, paint=Cracked(max_width=35, spacing=5, crack_layer=TECH.LAYER.PAYLOAD_NOTE, reserved_ends=(20, 0), reserved_corner=50))
                MT_80 = TECH.METAL.MT(line_width=80, paint=Cracked(max_width=35, spacing=5, reserved_ends=(20, 0), reserved_corner=50))

                # fitting_function_80 = None
                # fitting_function_20 = None
                fitting_function_80 = TECH.FITTING_FUNCTION.STUBBED(stub_width=80, stub_right_angle=False)
                fitting_function_20 = TECH.FITTING_FUNCTION.STUBBED(stub_width=20, stub_right_angle=False)
                # fitting_function_80 = TECH.FITTING_FUNCTION.Stubbed(stub_width=80, stub_right_angle=True)
                # fitting_function_20 = TECH.FITTING_FUNCTION.Stubbed(stub_width=20, stub_right_angle=True)
                # fitting_function_80 = TECH.FITTING_FUNCTION.SmoothCircular(radius=80)
                # fitting_function_20 = TECH.FITTING_FUNCTION.SmoothCircular(radius=20)
                insts += start_pads_0
                insts += start_pads_1
                insts += end_pads_c0
                insts += end_pads_t0
                insts += end_pads_b0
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
                        ),
                        fp.LinkBetween(
                            start_pads_1[0][MT].with_orientation(degrees=90),
                            end_pads_t0[1][MT].with_orientation(degrees=180),
                            path_control=[to(500, 1780, 0), to(600, 1880, 90)],
                            min_distance=20,
                            metal_line_type=[(0, MT_20)],
                        ),
                        fp.LinkBetween(
                            start_pads_0[1][MT].with_orientation(degrees=90),
                            end_pads_t0[2][MT].with_orientation(degrees=180),
                            path_control=[to(600, 1720, 0), to(700, 1820, 90)],
                            min_distance=20,
                            metal_line_type=[(0, M2_40), (300, MT_40)],
                        ),
                        fp.LinkBetween(
                            start_pads_1[1][MT].with_orientation(degrees=90),
                            end_pads_t0[3][MT].with_orientation(degrees=180),
                            path_control=[to(700, 1680, 0), to(800, 1780, 90)],
                            min_distance=20,
                            metal_line_type=[(0, MT_20)],
                        ),
                        # center
                        TECH.LINKER.MT80(
                            start=start_pads_1[2][fp.IOwnedPin, MT].with_orientation(degrees=90),
                            end=end_pads_c0[0][fp.IOwnedPin, MT].with_orientation(degrees=180),
                        ),
                        fp.LinkBetween(
                            start_pads_0[2][MT].with_orientation(degrees=90),
                            end_pads_c0[1][MT].with_orientation(degrees=-90),
                            start_distance=1080,
                            metal_line_type=[(0, M2_80), (300, MT_80)],
                        ),
                        # bottom
                        fp.LinkBetween(
                            start_pads_1[3][MT].with_orientation(degrees=90),
                            end_pads_b0[0][MT].with_orientation(degrees=90),
                            metal_line_type=[(0, MT_80), (-200, M2_80)],
                        ),
                        fp.LinkBetween(
                            start_pads_1[4][MT].with_orientation(degrees=90),
                            end_pads_b0[1][MT].with_orientation(degrees=90),
                            metal_line_type=[(0, MT_80)],
                        ),
                        fp.LinkBetween(
                            start_pads_0[3][MT].with_orientation(degrees=90),
                            end_pads_b0[2][MT].with_orientation(degrees=180),
                            metal_line_type=[(0, M2_40), (300, MT_40), (-200, M2_40)],
                        ),
                        fp.LinkBetween(
                            start_pads_1[5][MT].with_orientation(degrees=90),
                            end_pads_b0[3][MT].with_orientation(degrees=180),
                            metal_line_type=[(0, MT_20)],
                        ),
                        fp.LinkBetween(
                            start_pads_0[4][MT].with_orientation(degrees=90),
                            end_pads_b0[4][MT].with_orientation(degrees=180),
                            metal_line_type=[(0, M2_40), (300, MT_40), (-200, M2_40)],
                        ),
                        #
                        fp.LinkBetween(
                            start_pads_1[6][MT].with_orientation(degrees=90),
                            end_pads_b0[5][MT].with_orientation(degrees=180),
                            metal_line_type=[(-240, M2_20)],
                        ),
                        fp.LinkBetween(
                            start_pads_1[7][MT].with_orientation(degrees=90),
                            end_pads_b0[6][MT].with_orientation(degrees=180),
                            # start_distance=90,
                            metal_line_type=[(-200, M2_20)],
                        ),
                        fp.LinkBetween(
                            start_pads_1[8][MT].with_orientation(degrees=90),
                            end_pads_b0[7][MT].with_orientation(degrees=180),
                            # start_distance=60,
                            metal_line_type=[(-200, M2_20)],
                        ),
                        fp.LinkBetween(
                            start_pads_1[9][MT].with_orientation(degrees=90),
                            end_pads_b0[8][MT].with_orientation(degrees=180),
                            # start_distance=30,
                            metal_line_type=[(-200, M2_20)],
                        ),
                        fp.LinkBetween(
                            start_pads_1[10][MT].with_orientation(degrees=90),
                            end_pads_b0[9][MT].with_orientation(degrees=180),
                            metal_line_type=[(-270, M2_20)],
                        ),
                        #
                        fp.LinkBetween(
                            start_pads_0[5][MT].with_orientation(degrees=90),
                            end_pads_b0[10][MT].with_orientation(degrees=-90),
                            start_distance=90,
                            metal_line_type=[(0, M2_20)],
                            fitting_function=fitting_function_20,
                        ),
                        fp.LinkBetween(
                            start_pads_0[6][MT].with_orientation(degrees=90),
                            end_pads_b0[11][MT].with_orientation(degrees=-90),
                            start_distance=60,
                            metal_line_type=[(0, M2_20)],
                            fitting_function=fitting_function_20,
                        ),
                        fp.LinkBetween(
                            start_pads_0[7][MT].with_orientation(degrees=90),
                            end_pads_b0[12][MT].with_orientation(degrees=-90),
                            start_distance=30,
                            metal_line_type=[(0, M2_20)],
                            fitting_function=fitting_function_20,
                        ),
                        fp.LinkBetween(
                            start_pads_0[8][MT].with_orientation(degrees=0),
                            end_pads_b0[13][MT].with_orientation(degrees=-90),
                            start_distance=0,
                            metal_line_type=[(0, M2_20)],
                            fitting_function=fitting_function_20,
                        ),
                    ],
                )
                insts += links
                insts += TECH.METAL.MT(line_width=80, paint=Slotted(slot_layer=TECH.LAYER.PAYLOAD_NOTE))(fp.g.Polyline([(400, 1500), (800, 1500), (1100, 1800), (1800, 1800)]))
                insts += TECH.METAL.MT(line_width=80, paint=Slotted())(fp.g.Polyline([(400, 1300), (800, 1300), (1100, 1600), (1800, 1600)]))
                return insts, elems, ports


        if __name__ == "__main__":
            # import gpdk.components.all as components
            from gpdk.examples.example_linked_elec2 import LinkedElec2

            TECH = get_technology()
            output_file = TECH.OUTPUT.local_output_file(__file__)
            library = fp.Library()
            # =============================================================

            fp.clear_sketch_view(pdk.BondPad)
            device = LinkedElec2().use_sketch_view([pdk.BondPad])
            library += device
            # =============================================================
            fp.export_gds(library, file=output_file)
            # fp.export_schematic(device, tech=TECH, components=components, file=output_file.with_suffix(".design.json"))
            # fp.plot(library)

Run the full program once to generate the following GDS layout:

.. image:: image/metal_2_1.png

.. _fitting_function:

Corner Fitting
--------------------

The ``fitting_function`` parameter controls the corner geometry of metal routing paths. It is defined in ``fitting_function.py`` under ``gpdk/technology/``. The example demonstrate two available fitting functions: ``STUBBED`` and ``SMOOTH_CIRCULAR``.

    **STUBBED**: generates a stubbed path according to stub_width and stub_right_angle.

    **SMOOTH_CIRCULAR**: generates a smooth path by replacing the corners of the waypoint polyline with circular bends. The bend radius is specified by radius.

When controlling routing corners: if ``None`` or ``stub_right_angle=False``, the corner is right angle by default. If set the code to ``TECH.FITTING_FUNCTION.STUBBED`` with ``stub_right_angle=True``, the corner is a ``45°`` angle of the specified length ``stub_width``. If set to ``TECH.FITTING_FUNCTION.SMOOTH_CIRCULAR``, the corner becomes a rounded corner with the specified radius.

The ``fitting_function`` can be configured globally through ``metal_line_linker`` of ``fp.create_links`` or ``fp.Linked``, or specified individually in an ``fp.LinkBetween`` instance. Therefore, an individual link can use a different corner fitting from the default configuration.

We can modify the original script to obtain the code below, run it and check the corners in the generated layout.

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

Routing Distance Constraints
----------------------------------------

The routing distance can be configured using ``min_distance``, ``start_distance``, and ``end_distance``. These parameters can be configured globally through ``metal_line_linker`` or individually in each ``fp.LinkBetween`` instance.

* min_distance: Specifies the minimum distance constraint for the routing.
* start_distance: Specifies the distance constraint at the start of the route.
* end_distance: Specifies the distance constraint at the end of the route.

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

Reusable Metal Linkers
----------------------------------------

Reusable metal linkers are defined in the PDK under ``gpdk/technology/linker.py``. They provide predefined metal line types and routing parameters for commonly used metal routing configurations.

A PDK-defined linker can be called directly, as shown below:

.. code-block:: python

            TECH.LINKER.MT80(
                start=start_pads_1[2][fp.IOwnedPin, MT].with_orientation(degrees=90),
                end=end_pads_c0[0][fp.IOwnedPin, MT].with_orientation(degrees=180),)

In this example, ``TECH.LINKER.MT80`` is a reusable metal linker. Its metal line type and routing parameters are configured in the PDK, so users can apply the predefined configuration by specifying the start and end ports.

Custom Metal Line Styles
----------------------------------------

Metal line types can be configured at three levels：

#. Pre-defined metal line types are provided in ``gpdk/technology/metal`` (refer to :ref:`metal <technology-metal>`). For example, ``TECH.METAL.MT.W20`` is a predefined type with a fixed line width of 20.
#. Users can create custom metal line types in their application code by specifying ``line_width`` and ``paint``. These types can be assigned to variables and reused in different parts of the design.
#. Users can also specify ``line_width`` and ``paint`` directly when creating a metal geometry. No intermediate variable is needed, as the configured metal line type is immediately applied to the geometry.

The following example demonstrates the second and third configuration levels:

.. code-block:: python

        M2_80 = TECH.METAL.M2(line_width=80, paint=Cracked(max_width=35, spacing=5, crack_layer=TECH.LAYER.M2_DUMB, reserved_ends=(20, 0), reserved_corner=50))
        MT_80 = TECH.METAL.MT(line_width=80, paint=Cracked(max_width=35, spacing=5, reserved_ends=(20, 0), reserved_corner=50))

        insts += TECH.METAL.MT(line_width=80, paint=Slotted(slot_layer=TECH.LAYER.PAYLOAD_NOTE))(fp.g.Polyline([(400, 1500), (800, 1500), (1100, 1800), (1800, 1800)]))
        insts += TECH.METAL.MT(line_width=80, paint=Slotted())(fp.g.Polyline([(400, 1300), (800, 1300), (1100, 1600), (1800, 1600)]))

``Cracked`` creates a metal line with a cracked pattern, and ``Slotted`` creates a metal line with slots. Both can be applied directly to an ``fp.g.Polyline`` to draw standalone metal geometries, without creating a connection through ``fp.LinkBetween``.

In this example, ``M2_80`` and ``MT_80`` are custom metal line types created with a line width of 80 and the ``Cracked`` paint style. They can be reused wherever these types are needed.

The last two statements demonstrate inline configuration. Instead of assigning the configured metal line type to a variable, ``line_width`` and ``paint`` are passed directly to ``TECH.METAL.MT()``. The returned type is immediately applied to an ``fp.g.Polyline`` to draw the metal geometry.

.. image:: image/metal_2_4.png

Custom Via Placement
----------------------------------------

Via instances can be created and positioned independently before being used in a metal routing. In ``gpdk/examples/example_linked_elec3.py``, vias are created using the PDK via component and positioned with ``rotated()`` and ``translated()``.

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

The following example shows how to use ``fp.ViaWaypoint`` in metal routing:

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

The terminal orientation and metal line type can be configured using ``with_orientation()`` and ``with_metal_line_type()``, respectively. The orientation should be set according to the intended connection direction of the port. For example, the start ports in the code above are assigned an orientation of 90 degrees and the metal line type ``M2_40``, while the end ports are assigned an orientation of 180 degrees.

.. code-block:: python

        start_pads_0[0][MT].with_orientation(degrees=90).with_metal_line_type(M2_40)
        end_pads_t0[0][MT].with_orientation(degrees=180),


.. note::

    #. Ensure sufficient space for ``min_distance``, ``start_distance``, and ``end_distance`` constraints. Insufficient space may prevent the routing constraints from being satisfied.
    #. Even if the start and end coordinates are correct, improper port orientations may result in unexpected routing paths or routing failures. When using ``with_orientation()``, set the orientation according to the desired direction for the metal line to enter or exit the port.
    #. Ensure that intermediate waypoints in ``path_control`` are properly positioned, with sufficient space between adjacent waypoints for bends.
    #. After generating the links, inspect the resulting metal geometry and via locations. Check for unexpected turns, incorrect port connections, insufficient spacing, and unintended overlaps with other layout elements.
