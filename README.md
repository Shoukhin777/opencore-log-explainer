# OpenCore Log Explainer

Explains where a Hackintosh start stopped and what to try. Reads an OpenCore log or the last line on the screen and answers in plain words.

**Created and owned by Shoukhin.** Python 3.10 or later, standard library only. Part of the [Hackintosh Guide](https://github.com/Shoukhin777/hackintosh-guide).

## Use it

With the log that the DEBUG build of OpenCore writes to the stick:

    python tool.py opencore-2027-01-01-120000.txt

Or with a line that you see on the screen:

    $ python tool.py --text "Still waiting for root device"

    Reached: disks and USB (step 5 of 8)
    Last line: Still waiting for root device

    Found, line 1: Still waiting for root device
      macOS has lost the disk or stick that it started from.
      1. Put the stick into another port. Try a USB 2 port.
      2. Make a USB map. More than 15 ports on one controller is the usual cause.
      3. BIOS: XHCI Hand-off on, disk mode AHCI.
      4. Comet Lake and some others: add SSDT-RHUB.

## Example with a log

    $ python tool.py example.txt

    Reached: OpenCore (step 1 of 8)
    Last line: 01:377 00:465 OCB: System has no boot entries

    Found, line 8: 01:377 00:465 OCB: System has no boot entries
      OpenCore finds nothing that it may start.
      1. Set Misc > Security > ScanPolicy to 0.
      2. Check that an HFS driver (HfsPlus.efi) is there, for the installer and recovery.
      3. Set the disk mode to AHCI in the BIOS.

    Found, line 5: 00:431 00:029 OC: Driver HfsPlus.efi at 0 cannot be found!
      The config names a driver that is not in EFI/OC/Drivers.
      1. Add the file, or switch the entry off. The spelling must match exactly.

**Found** means that the message appears only when something is wrong. **Possible** means that the line is also part of a normal start; it counts only because the text ends there.

`--json` gives the same as data. The exit code is 0 if something was found, and 1 if not.

To add a message, add one entry to [rules.py](rules.py). The rules are based on the troubleshooting pages of the OpenCore Install Guide and the release notes of the drivers, read on 1 January 2027, and are written in my own words.

## Limits

It knows common messages from OpenCore and from the macOS start. A message that it does not know may still be the cause. Lines that also appear in a normal start are marked as possible, not as certain.

Apple allows macOS only on its own computers. Read the [notes about the license](https://github.com/Shoukhin777/hackintosh-guide/blob/main/docs/01-before-you-start.md#is-it-allowed) first.

## Tests

    python -m unittest -v

The tests run on Linux and Windows with Python 3.10 and 3.13.

## License

MIT. Apple, Mac and macOS are trademarks of Apple Inc. This project has nothing to do with Apple.
