PhotoCAD User Manual
====================================

**PhotoCAD** is a Python-based design platform for photonic integrated circuits (PICs). With **fnpcell**, you can build reusable parametric cells (PCells) and define how their optical ports and electrical pins connect. After moving a component, rerun the script to regenerate the waveguides and metal lines. PhotoCAD's layout algorithms preserve the shape of each component and keep connections aligned and gap-free at any angle.

If you are new to **PhotoCAD**, start with :doc:`02_QuickStart/index` to set up your workspace and run your first script. In the **Guides** section, :doc:`create_first_pcell/index` shows how to create a parametric pad. The :doc:`circuit design guide <04_Circuit/index>` then covers component placement and routing.

The **Examples** section shows how to build circuits such as MMI trees and MZI arrays. It also covers how to preview layouts with Sketch View and exclude dummy fill from selected areas.

In **Support and Changelog**, you can consult the **fnpcell** API reference, review release notes, find answers to frequently asked questions and contact technical support.

.. toctree::
   :hidden:

   01_Installation/index
   02_QuickStart/index
   QuickStart/quickstart



.. toctree::
   :caption: Guides
   :hidden:

   create_first_pcell/index
   03_components/index
   04_Circuit/index
   07_Psim/index
   06_GPDK/index
   05_common_methods/index
   04_autorouting/index
   10_awg/index

.. toctree::
   :caption: Examples
   :hidden:

   04_examples/circuit_mmi_tree
   04_examples/circuit_mzi_array
   04_examples/sketch_view
   04_examples/dummy_fill_exclusion

.. toctree::
   :caption: Support and Changelog
   :hidden:

   fnpcell/index
   Release_notes/index
   Frequent_question/index
   AboutUS




