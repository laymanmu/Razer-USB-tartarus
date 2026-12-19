#!/usr/bin/env python3
import signal
import usb.core

from tartlib.usbkernel import getDevice, claimInterface, releaseDevice
from tartlib.process import TartDataProcessor

VENDOR_ID = 0x1532    # Razer
PRODUCT_ID = 0x0208   # Tartarus Chroma


def request_shutdown(signum, frame):
  """ Let SIGTERM from a service manager exit through the same cleanup path """
  raise KeyboardInterrupt


dev = None
processor = None
interface_claimed = False
detached = False

signal.signal(signal.SIGTERM, request_shutdown)

try:
  # Get the device and claim it from the kernel
  dev = getDevice(VENDOR_ID, PRODUCT_ID)
  detached = claimInterface(dev)
  interface_claimed = True
  endpoint = dev[0][(0, 0)][0]

  # Initialize the processor and output device
  processor = TartDataProcessor()

  while True:
    try:
      data = dev.read(endpoint.bEndpointAddress, endpoint.wMaxPacketSize)
      if processor.processData(data) == -1:
        break

    except usb.core.USBError as e:
      # pyusb raises USBTimeoutError (errno 110) when no button is pressed.
      # Older pyusb versions only set the message, so accept both forms.
      if e.errno == 110 or 'timed out' in str(e).lower():
        continue
      print("USB error: %s" % e)
      break

except KeyboardInterrupt:
  print("Interrupted, shutting down...")

finally:
  # Never leave a held key stuck down on exit.
  if processor is not None:
    try:
      processor.simulator.release_held()
    except Exception as e:
      print("Could not release held keys cleanly: %s" % e)

  # Only reattach the driver if we actually detached it, and never let a
  # cleanup failure hide the original exception.
  if interface_claimed:
    try:
      releaseDevice(dev, detached=detached)
    except Exception as e:
      print("Could not release device cleanly: %s" % e)
