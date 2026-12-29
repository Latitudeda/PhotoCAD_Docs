PhotoCAD V2.0.27
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

PhotoCAD V2.0.27 improves GDS import and export, automatic routing, metal connections, multilayer geometry queries and polygon repair. This release upgrades ``fnpcell-router`` to **1.2.0**. The new routing features are available through ``auto_links``.

Added
------------------------------

#. **Automatic routing with** ``fnpcell-router`` **1.2.0**

   * ``auto_links`` now supports ports oriented at oblique angles.
   * The router uses continuous U-bends in place of stair-step bends to simplify routes and reduce connection errors.
   * The new ``min_straight_between_bends`` parameter sets the minimum straight waveguide length between consecutive bends. The constraint depends on how the route is generated.

     * On a regular route, three consecutive bends form two intermediate straight sections. At least one of the two sections must meet the minimum length.
     * When the router adds a U-bend to increase the route length, every straight section between bends in the added U-bend must meet the minimum length.

   * When matching bend counts across nets, all start ports must have the same orientation, and all end ports must have the same orientation. The router raises an error if either condition is violated.
   * A group of nets can include bends of different angles, including non-90° bends at oblique ports. When matching bend counts, each net must have the same number of bends at each angle.

#. **Routing controls for** ``fp.LinkBetween``

   * You can now combine ``Waypoint`` and ``Wayline`` entries in ``path_control`` to define a route.
   * The new ``match_uturns`` parameter lets you specify which U-turns to adjust when matching route lengths.

#. **Multilayer polygon queries**

   ``polygon_sets()`` retrieves polygon sets for multiple layers in one call. This reduces repeated passes over the layout when collecting layer statistics, running design rule checks or processing geometry.

#. **Line cap extensions**

   ``LineCapExtension`` provides additional control over the shape of line ends and the way they join curves.

#. **Metal routing rules**

   Use ``TECH.LINK.METAL_ROUTING`` to select the automatic metal routing rules. This helps avoid routes that double back and irregular shapes at connection points.

#. **Corner patches for PCells**

   Use ``PCell.use_concave_corner_patches()`` with ``fp.util.ConcavePatchConfig`` to generate patches for acute or concave corners on selected layers when building a PCell.

Improved
------------------------------

#. **Connections between transitions and bends**

   When a route required a taper or transition and ended at a bend, ``fp.LinkBetween`` could generate a stray segment. You can now connect the ports in either order without placing the taper or transition first.

#. **GDS import and export**

   The GDSII settings ``READER = 2`` and ``WRITER = 2`` improve the speed of GDS import and ``export_gds()``. They also handle cell hierarchies, arrays, ports, units and transformations more consistently.

#. **Metal connections between offset ports**

   For small port offsets, the router can now create a diagonal connection at approximately 45°. This reduces the need to adjust the ``STUBBED`` width manually.

#. **JsonCell import**

   Cells imported from GDS or JSON through ``JsonCell`` can now use the default ``auto_flatten=False`` without a separate allowlist. This also prevents unwanted suffixes on foundry black-box cell names.

#. **GDS cell replacement and port visibility**

   * ``replace_cells_in_gds()`` now replaces cells more quickly, making it easier to replace black-box cells with their white-box implementations.
   * The ``max_port_depth`` parameter of ``fp.export_gds()`` now controls port visibility across the entire hierarchy. Use it to hide ports below a specified depth.

Fixed
------------------------------

#. With ``ENGINE = 2`` in ``GEOMETRY``, applying ``buffered()`` to curves defined by multiple points no longer produces 1 nm jagged edges.

#. Fixed an issue that caused ``fillet()`` to produce incorrect results for certain polygons.

#. Fixed an issue that caused shapes in ``fp.el.Group`` to appear in the wrong position after a call to ``polygon_set()``.

#. Fixed an intermittent issue that prevented ``use_sketch_view`` from applying to targets specified by type.

#. ``fp.el.Circle()`` now accepts ``angle_step`` to set the angular sampling interval, consistent with the underlying ``Circle`` class.

#. Numeric values passed to ``start_factory`` and ``end_factory`` must now be finite and greater than zero. This prevents zero-length adapters from reversing port orientations and causing incorrect connections.

.. note::

   Contact technical support for the full documentation, parameter settings and example package for ``fnpcell-router`` 1.2.0 and ``auto_links``.
