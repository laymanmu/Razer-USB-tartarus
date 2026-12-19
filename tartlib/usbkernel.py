import usb.core
import usb.util


def getDevice(vendorID, productID):
  ''' Return the device object '''

  dev = usb.core.find(idVendor=vendorID, idProduct=productID)

  if dev is None:
    raise ValueError('Device not found')

  return dev


def claimInterface(dev, interface=0):
  ''' Claim the interface, detaching the kernel driver first if needed.

      Returns True if a kernel driver was detached, so the caller knows
      whether it must be reattached when the interface is released. '''

  detached = False
  try:
    if dev.is_kernel_driver_active(interface):
      dev.detach_kernel_driver(interface)
      detached = True

    # Claim even when no kernel driver was active: a previous run may have
    # left the device detached, but the interface still needs claiming.
    usb.util.claim_interface(dev, interface)

  except Exception:
    # Do not leave the device detached if claiming failed.
    if detached:
      try:
        dev.attach_kernel_driver(interface)
      except Exception:
        pass
    raise

  return detached


def releaseDevice(dev, interface=0, detached=True):
  ''' Release the interface and reattach the kernel driver only if needed '''

  errors = []
  try:
    usb.util.release_interface(dev, interface)
  except Exception as e:
    errors.append('release: %s' % e)

  # Always try to reattach, even if releasing the interface failed.
  if detached:
    try:
      dev.attach_kernel_driver(interface)
    except Exception as e:
      errors.append('attach: %s' % e)

  if errors:
    raise Exception('Could not release device: %s' % '; '.join(errors))
