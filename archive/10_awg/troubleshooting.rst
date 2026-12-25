Troubleshooting
===============

Start with the file or port you expected to find. Run each example in
a separate folder if you need to distinguish new results from earlier
exports.

The script cannot import gds_layout
-----------------------------------

Save the complete script from :doc:`gds_layout` as ``gds_layout.py``
in the same directory as the example. The examples import its
``model`` dictionary and ``output`` path. An existing GDS file alone
cannot provide these Python objects.

The MMI layout has no spectrum
------------------------------

The example in :doc:`mmi_configuration` inherits
``OnlyGDSOutputUnlock=True``. To inspect transmission, start with
:doc:`single_run`, apply the MMI settings before calling ``AWGSIMA``
and keep ``ReverseRunUnlock=False``. Check the raw power columns before
interpreting the processed channel metrics.

Shift produces a warning
------------------------

In :doc:`waveguide_placement`, the module can issue a ``UserWarning``
about the input type even when the shift is a float. Check that the
value is a single number such as ``0.5``. If both files were written,
compare the printed ``Out_0`` positions. A change from 426.528 to
425.828 µm in x confirms the shift in this example.

For a list of offsets, use relative placement and check that the
list length matches the active output count. Absolute placement also
counts dummy tapers. Check these counts with the MMI disabled.

A channel peak is missing or clipped
------------------------------------

Open the raw workbook and plot the affected channel as in
:doc:`tolerance_analysis`. If its maximum falls on the first or last
wavelength sample, widen ``BandwidthOfSpetrum`` and repeat the run.
Increase ``SampleNumberOfWavelength`` to preserve the wavelength step.
For example, 401 points across 14.4 nm and 801 points across 28.8 nm
both give a step of 0.036 nm. Enter the wider span as ``0.0288`` in µm.

If the trace has several comparable peaks, inspect the full curve
before assigning a channel center. In a tolerance run, use
``OnlyRawDataOutputUnlock=True`` to retain the individual traces
without relying on automatic peak analysis.

The tolerance workbooks are missing
-----------------------------------

Check the folder printed by the script. Tolerance runs write to
``DataOutputFilePathError``. Look for files beginning with
``AWGRawData_ErrorAnalysisData_RunNumber_`` and compare their count
with ``ErrorAnalysisgNumber``. If the run stopped early, check the
first exception in the console before using the partial results.
