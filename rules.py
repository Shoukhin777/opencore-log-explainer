"""Known messages from OpenCore and from the macOS start. Written in my own words; the sources are in the README.

Each rule: (pattern, stage, what it means, what to do). Patterns ignore case and count spaces loosely.
"""
STAGES = ['OpenCore', 'hand-over to macOS', 'kernel', 'hardware search', 'disks and USB', 'security chip', 'graphics', 'installer and login']

# a line that shows how far the start has come
MARKS = [
    (r'^\s*\d+:\d+\s+\d+:\d+\s+OC|\bOC: |\bOCS: |\bOCB: |\bOCA: ', 0), (r'\[EB\|#LOG|EXITBS:START|EndRandomSeed|#\[EB', 1), (r'Darwin Kernel Version|\bkext submap|vm_page_bootstrap|ACPICPU: ProcessorId', 2),
    (r'PCI configuration begin|AppleACPIPlatform|RTC: |HPET|Previous shutdown cause', 3), (r'apfs_module_start|Waiting for root device|AppleUSB|IONVMe|BSD root', 4), (r'DSMOS has arrived|AppleSMC', 5), (r'IOConsoleUsers|gIOScreenLock|AppleGraphics', 6), (r'loginwindow|WindowServer|Installer Progress|ramrod', 7),
]

RULES = [
    # OpenCore itself
    (r'no vault provided', 0, 'OpenCore expects signed files and finds none.', ['Set Misc > Security > Vault to Optional. Capital O.']),
    (r'Invalid Vault mode', 0, 'The value of Vault is misspelled.', ['Set Misc > Security > Vault to exactly Optional.']),
    (r'Failed to find SB model', 0, 'The value of SecureBootModel is misspelled.', ['Set Misc > Security > SecureBootModel to exactly Disabled (or Default).']),
    (r'Incompatible OpenRuntime', 0, 'The files come from different OpenCore versions.', ['Copy BOOTx64.efi, OpenCore.efi and OpenRuntime.efi from the same download.']),
    (r'Driver \S+\.efi at \d+ cannot be found', 0, 'The config names a driver that is not in EFI/OC/Drivers.', ['Add the file, or switch the entry off. The spelling must match exactly.']),
    (r'OCS: No schema for', 0, 'The config holds settings that this OpenCore version does not know.', ['Compare your config with the Sample.plist of your version. opencore-update-check does that.', 'If the names are KernelAndKextPatches, RtVariables or SMBIOS, the file comes from Clover. Start again from Sample.plist.']),
    (r'OCS: Missing key', 0, 'The config lacks settings that this OpenCore version expects.', ['Add them from the Sample.plist of your version. opencore-update-check can do that in a copy.']),
    (r'Failed to parse real field', 0, 'A number was saved in the wrong form, usually HaltLevel.', ['Open the file in a text editor and change <real> to <integer> for that value.']),
    (r'OcScanForBootEntries failure|failed to match a default boot option|System has no boot entries', 0, 'OpenCore finds nothing that it may start.', ['Set Misc > Security > ScanPolicy to 0.', 'Check that an HFS driver (HfsPlus.efi) is there, for the installer and recovery.', 'Set the disk mode to AHCI in the BIOS.']),
    (r'Failed to open OpenCore image.*Access Denied', 0, 'The firmware blocks OpenCore although Secure Boot is off. This happens on some Microsoft Surface models.', ['Switch on UEFI > Quirks > DisableSecurityPolicy.']),
    (r'BOOT FAIL', 0, 'The old-style start code cannot find EFI/OC/OpenCore.efi.', ['Check that the folder EFI lies directly on the start partition.']),
    (r'Memory pool allocation failure', 0, 'The firmware does not hand out enough memory.', ['Switch on Above 4G Decoding in the BIOS.', 'Switch off CSM (Legacy Boot).', 'Update the BIOS.']),
    (r'Buffer Too Small', 0, 'The firmware does not hand out enough memory.', ['Switch on Above 4G Decoding in the BIOS.']),
    (r'Only \d+/256 slide values are usable', 0, 'Parts of the low memory are taken. macOS can still start if ProvideCustomSlide is on.', ['Keep Booter > Quirks > ProvideCustomSlide on.', 'If you see "Couldn\'t allocate runtime area" as well, switch on DevirtualiseMmio and read about slide values in the official guide.']),
    (r'Couldn.?t allocate runtime area', 0, 'macOS finds no free space in the low memory.', ['Switch on Above 4G Decoding and switch off CSM in the BIOS.', 'Use DevirtualiseMmio with ProvideCustomSlide, and set a slide value as the official guide describes.']),
    (r'No suitable signature|Apple Secure Boot prohibits|LoadImage failed.*Security Violation', 0, 'Apple Secure Boot is on, but this macOS has no matching signature on the disk.', ['Set Misc > Security > SecureBootModel to Disabled.']),
    (r'Plist only kext has CFBundleExecutable', 0, 'A kext has a program inside, but its ExecutablePath is empty in the config.', ['Fill in Contents/MacOS/name, or let ProperTree make a new snapshot (Ctrl+Shift+R).']),
    (r'Prelinked injection \S+.*(?:Invalid Parameter|Not Found|Unsupported)|OC: .*kext.*(?:Not Found|Invalid Parameter)', 0, 'OpenCore could not load one of the kexts.', ['Check that its folder and its ExecutablePath exist.', 'Put the kexts that it needs above it. opencore-efi-check finds both.']),
    (r'MAT support is 0', 0, 'This firmware is of the older kind.', ['Use EnableWriteUnprotector on, RebuildAppleMemoryMap off, SyncRuntimePermissions off.']),
    # hand-over
    (r'EXITBS:START|EndRandomSeed', 1, 'If the screen stops here, the hand-over from the firmware to the macOS kernel failed.', ['Firmware from 2018 or later: EnableWriteUnprotector off, RebuildAppleMemoryMap on, SyncRuntimePermissions on. Older firmware: the other way round.', 'SetupVirtualMap: off on Comet Lake, Ice Lake, B550 and A520, and on many X570 boards. On for most older boards.', 'Intel: switch off CFG Lock in the BIOS, or switch on AppleXcpmCfgLock.', 'AMD: use the newest AMD patches, enter your core count, and switch on ProvideCurrentCpuInfo.']),
    (r'LD:OFS\].*Err\(0xE\)', 1, 'The helper partition of macOS (Preboot) is out of date.', ['Start the recovery system, open the Terminal and run: diskutil apfs updatePreboot "/Volumes/Name of your macOS disk".']),
    (r'This version of Mac ?OS X is not supported', 1, 'The chosen Mac model is too old for this macOS.', ['Choose a model that this version supports. For macOS 26: iMac20,1, iMac20,2, MacPro7,1, MacBookPro16,1, 16,2 or 16,4.']),
    # kernel
    (r'Cannot perform kext summary|Invalid frame pointer', 2, 'The kernel stopped on a broken or wrongly ordered kext, or on a wrong memory setting.', ['Lilu first, then VirtualSMC, then the rest. A plug-in comes after its main kext.', 'Keep only one copy of VoodooInput switched on.', 'If the kexts are fine, check DevirtualiseMmio and SetupVirtualMap.']),
    (r'cckprng_int_gen', 2, 'The SMC replacement is missing, or the table SSDT-CPUR is used on the wrong board.', ['Add VirtualSMC.kext, after Lilu.', 'Use SSDT-CPUR only on B550 and A520 boards.']),
    (r'max_cpus_from_firmware not yet initialized', 2, 'The firmware does not tell macOS the number of processor cores.', ['Switch on Booter > Quirks > AvoidRuntimeDefrag.']),
    (r'AppleIntelMCEReporter', 2, 'macOS believes that the PC has two processors.', ['Add AppleMCEReporterDisabler.kext. It is needed for AMD and dual-processor systems with a MacPro or iMacPro model name.']),
    (r'panic.*AppleIntelCPUPowerManagement|AppleIntelCPUPowerManagement.*panic', 2, 'The old processor power driver does not fit this PC.', ['AMD: switch on Kernel > Emulate > DummyPowerManagement and remove NullCPUPowerManagement.', 'Ivy Bridge and older with CFG Lock: switch on AppleCpuPmCfgLock.']),
    (r'panic.*LAPIC|LAPIC.*panic|lapic interrupt', 2, 'Known from HP computers.', ['Switch on Kernel > Quirks > LapicKernelPanic.']),
    # hardware
    (r'PCI configuration begin|RTC: Only single RAM|HID: Legacy shim|Previous shutdown cause', 3, 'If the screen stops here, macOS is stuck while it looks at the parts of the PC.', ['Update the BIOS. Switch on Above 4G Decoding, or else try the boot argument npci=0x2000, then npci=0x3000. Never both.', 'Check that SSDT-EC (or EC-USBX) is there and switched on.', 'Intel 300 series and newer: add SSDT-AWAC. Z390, B360, H370, H310: also SSDT-PMC.', 'Older laptops: SSDTTime > FixHPET.']),
    (r'panic.*AppleIntelI210Ethernet|AppleIntelI210Ethernet.*panic', 3, 'The setting for the Intel I225-V network chip stands at the wrong address.', ['Look up the real PciRoot path with gfxutil and use that.']),
    (r'Wrong CD Clock Frequency', 6, 'Known from Ice Lake laptops.', ['Add the boot argument -igfxcdc.']),
    # disks and USB
    (r'still waiting for root device|waiting for root device|Waiting on.*IOProviderClass.*IOResources', 4, 'macOS has lost the disk or stick that it started from.', ['Put the stick into another port. Try a USB 2 port.', 'Make a USB map. More than 15 ports on one controller is the usual cause.', 'BIOS: XHCI Hand-off on, disk mode AHCI.', 'Comet Lake and some others: add SSDT-RHUB.']),
    (r'AppleUSBHostPort::createDevice: failed to create device', 4, 'macOS 11.3 and later break the setting XhciPortLimit.', ['Make a USB map, then switch off Kernel > Quirks > XhciPortLimit.']),
    (r'panic.*(?:nvme|IONVMeFamily)|IONVMeController.*(?:fatal|timeout)', 4, 'The NVMe drive or its power saving causes a crash.', ['Update the firmware of the drive. Add NVMeFix.kext.', 'Samsung PM981, PM991 and Micron 2200S are known for this. Use another drive for macOS.']),
    # smc
    (r'kextd stall\[\d+\].*AppleACPICPU', 5, 'The SMC replacement is missing or loads too early.', ['Add VirtualSMC.kext after Lilu.kext. Never use FakeSMC at the same time.']),
    (r'ramrod', 5, 'If the installer starts again and again at this point, the SMC replacement does not work properly.', ['Use the newest Lilu and VirtualSMC. Try the boot argument vsmcgen=1.']),
    # graphics
    (r'gIOScreenLock|IOConsoleUsers|gIOLockState', 6, 'If the screen stops or turns black here, the graphics driver did not start.', ['AMD RX 5000 and 6000: add the boot argument agdpmod=pikera, and try another output of the card.', 'Intel graphics: check the ig-platform-id. hackintosh-graphics-helper does that. Coffee and Comet Lake desktops: try 00009B3E.', 'Coffee Lake laptops and newer: add SSDT-PNLF and the boot argument -igfxblr.', 'BIOS: CSM off.', 'macOS 26 with an AMD card: update Lilu to 1.7.2 or later. If it still stops, test without WhateverGreen.']),
    (r'panic.*(?:AMDRadeon|AMDSupport|AMDFramebuffer)|(?:AMDRadeon|AMDSupport)\S*.*panic', 6, 'The AMD graphics driver crashed.', ['Update Lilu to 1.7.2 or later. It fixes a crash with AMD cards on macOS 26.', 'Still crashing on macOS 26: test without WhateverGreen.kext.']),
    (r'Forcing CS_RUNTIME for entitlement', 7, 'This is not an error. macOS is sealing its system volume, and that takes long.', ['Wait. Do not switch the PC off.']),
    # installer
    (r'recovery server could not be contacted|server cannot be contacted', 7, 'The installer has no internet connection.', ['Use a network cable, and check that the kext for your network chip is loaded.', 'Check date and time in the Terminal of the installer.']),
    (r'firmware update in order to install', 7, 'The installer does not accept the data of the chosen Mac model.', ['PlatformInfo > Automatic on, UpdateSMBIOSMode Create. Dell and VAIO: Custom, together with CustomSMBIOSGuid.', 'Use the newest OpenCore and a supported model name.']),
    (r'MediaKit reports not enough space', 7, 'The start partition of the disk is too small. Windows makes it 100 MB, macOS wants 200 MB.', ['Erase the whole disk instead of one partition (View > Show All Devices). That deletes everything on it.', 'To keep Windows, make the start partition bigger first.']),
    (r'installer.*(?:is damaged|can.t be used to install)', 7, 'The installer file is broken or its certificate has run out.', ['Download the installer again.']),
]
