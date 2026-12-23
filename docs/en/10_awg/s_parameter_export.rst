S-Parameter Export
==================

The S-parameter file gives the magnitude and phase for each port pair.
This example reads the response from ``In_0`` to ``Out_7`` and checks it
against channel 8 in the raw power workbook. Port names start at zero,
while workbook channels start at one.

Enable the export
-----------------

The :doc:`single_run` script already sets ``SparaExtractUnlock=True`` and
uses ``SparaMeterFilePath`` for the output directory. Run that script once
to create ``Sparameter_*.dat`` alongside the workbooks. If you have already
completed that example, use the same files for this step.

The file begins with the port names and sides. The 1 × 16 design has 17
ports, so its export contains 289 ordered port pairs. Each block begins
with a port header followed by the number of rows and columns. The block
used here begins with these two lines.

.. code-block:: text

   ("Out_7","mode 1",1,"In_0",1,"transmission")
   (401,3)

The first port in the header is the destination and the second is the
source. The 401 rows contain frequency in Hz, linear magnitude and phase
in radians. Frequency decreases as wavelength increases. The script
converts frequency to wavelength in nm and keeps the original row order.

Plot a port pair
----------------

Save this block as ``s_parameter_export.py`` beside ``single_run.py`` and
run it. The script uses the port names to find the block and saves
``awg_sparameter.png`` in the run folder.

.. code-block:: python

   from ast import literal_eval
   from pathlib import Path

   import matplotlib.pyplot as plt
   import numpy as np
   from openpyxl import load_workbook

   root = Path(__file__).resolve().parent / "local"
   output = root / (root / "last_run.txt").read_text().strip()
   file, = output.glob("Sparameter_*.dat")
   with file.open(encoding="utf-8") as stream:
       for line in stream:
           if not line.startswith('("'):
               continue
           header = literal_eval(line)
           rows, cols = literal_eval(next(stream))
           block = np.loadtxt(stream, max_rows=rows)
           if header[0] == "Out_7" and header[3] == "In_0":
               break
       else:
           raise ValueError("Port pair missing from the export")

   frequency, magnitude, phase = block.T
   wavelength = 299792458e9 / frequency
   transmission = 20 * np.log10(magnitude)

   # Workbook channel 8 corresponds to GDS port Out_7
   raw, = output.glob("AWG_raw_data_*.xlsx")
   book = load_workbook(raw, read_only=True, data_only=True)
   data = np.array(list(book.active.values)[1:], dtype=float)
   book.close()
   np.testing.assert_allclose(wavelength, data[:, 0] * 1000)
   np.testing.assert_allclose(transmission, data[:, 16], atol=1e-6)

   peak = magnitude.argmax()
   print(f"Peak wavelength = {wavelength[peak]:.3f} nm")
   print(f"Peak magnitude = {magnitude[peak]:.6f}")
   print(f"Peak transmission = {transmission[peak]:.3f} dB")

   fig, (top, bottom) = plt.subplots(2, 1, sharex=True, figsize=(9, 4.8))
   top.plot(wavelength, magnitude, color="#315eab")
   top.set(ylabel="Magnitude", title="In_0 to Out_7")
   bottom.plot(wavelength, phase, color="#00776d")
   bottom.set(xlabel="Wavelength (nm)", ylabel="Phase (rad)")
   for ax in (top, bottom):
       ax.axvline(wavelength[peak], color="#b04a13", ls="--", lw=1)
       ax.grid(alpha=0.2)
   fig.tight_layout()
   fig.savefig(output / "awg_sparameter.png", dpi=160)
   plt.show()

.. figure:: image/awg_sparameter.png
   :width: 680px
   :align: center
   :alt: Magnitude and phase for In_0 to Out_7 plotted against wavelength. The peak magnitude occurs at 1549.604 nm.

   The dashed line marks the wavelength of maximum transmission.
   The lower panel shows the phase values as stored in the file.

.. code-block:: text

   Peak wavelength = 1549.604 nm
   Peak magnitude = 0.848308
   Peak transmission = -1.429 dB

Check the power spectrum
------------------------

The power ratio is the square of the magnitude. Converting it to dB gives
``20 * log10(magnitude)``. At the peak, a magnitude of 0.848308 corresponds
to about 72% of the input power and an insertion loss of 1.429 dB.

For the 1 mW input reference in this example, the transmission in dB
has the same numerical value as the output power in dBm. The two checks
compare all 401 wavelengths and power values with the raw workbook.
Column index 16 selects the dBm values for channel 8. To inspect another
channel, change both the output port and the column index. For channel
``n``, use port ``Out_(n-1)`` and column index ``2 * n``.
