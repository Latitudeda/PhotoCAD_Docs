Black Box Cell Names
^^^^^^^^^^^^^^^^^^^^^^^^^^

The FAB typically requires fixed black box cells to retain their exact assigned names in the submitted GDS. This requirement prohibits adding suffixes during export. For example, a fixed black box cell supplied as ``BB_Cell`` must appear under that same name in the submitted GDS. A placement-specific subcell named ``BB_Cell_x1`` or ``BB_Cell_x2`` has a different GDS cell name and violates the naming requirement.

PhotoCAD can generate such subcells when automatically flattening off-grid transforms. This PDK sets ``black_box=True`` on its fixed black box ``JsonCell`` classes so that PhotoCAD excludes those cells from automatic flattening and preserves the FAB-assigned cell names during standard GDS export.

.. note::

    When placing FAB-supplied fixed black box cells, avoid operations that move points off the GDS grid, such as translations by fractional grid steps, rotations by angles other than multiples of 90 degrees, and mirroring about off-grid axes. Rounding during export can misalign cell ports and connected routes.