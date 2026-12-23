Introduction
============

An arrayed waveguide grating (AWG) separates light at different wavelengths
into different output waveguides. The 1 × 16 AWG below has one input, 45
array waveguides and 16 outputs. Its design center wavelength is 1550 nm,
with a target spacing of 0.8 nm between adjacent output channels.

How the AWG separates wavelengths
---------------------------------

.. figure:: image/awg_layout.png
   :alt: Light enters the upper star coupler, travels through 45 U-shaped waveguides and reaches the lower star coupler with 16 outputs.
   :align: center
   :width: 720px

   Core geometry from the :doc:`Quick Start <quick_start>` GDS file,
   rotated for display. The colors identify parts of the device on the
   same layout layer.

Light spreads across the input star coupler and enters the array. Each
successive arm is slightly longer than its neighbor. This length difference
introduces a phase shift that depends on the wavelength.

The fields from the arms interfere in the output star coupler. As the
wavelength changes, the focus moves along the row of output waveguides.
Each output therefore has a transmission peak at a different wavelength.

The short tapers at the edges of each group are dummy waveguides. They
appear in the layout but do not add ports or connect the two star couplers.

From a model to a layout
------------------------

The ``awg_wizard`` module uses a Python dictionary to describe the AWG.
In the :doc:`quick_start` example, ``AWGSIMA(model)`` calculates the geometry,
simulates the power at each output and writes the layout to a GDS file.

Two kinds of spacing matter in this example. **Channel spacing** is the
wavelength difference between adjacent transmission peaks, measured in nm.
**Waveguide pitch** is the physical distance between adjacent waveguide
centers at a star coupler, measured in µm. See :doc:`parameters` for the
dictionary keys that control each one.
