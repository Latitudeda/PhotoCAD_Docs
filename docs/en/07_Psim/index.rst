Post Layout Simulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

After routing a photonic circuit in PhotoCAD, you can use PSim to calculate how much light reaches each output port at different wavelengths. Post-layout simulation takes into account the components in the layout, the waveguides between them and the way their ports are connected.

This chapter first shows how to define a simulation model for a PCell by passing parameters to a built-in PSim model or importing S-parameters from a file. It then shows how to combine PCell models into a circuit model and calculate the transmission spectra of an eight-channel wavelength demultiplexer.

.. toctree::

   pcell_sim_model
   circuit_sim_model

