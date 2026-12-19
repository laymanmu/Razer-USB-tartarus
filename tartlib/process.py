
from tartlib.mapping.hardware import *
from tartlib.mapping.state import *

from tartlib.debug import *
from tartlib.device import DeviceSimulator



class TartDataProcessor():
  """ Processor for data from Razer Tartarus """

  def __init__(self):

    self.old_presses = ""

    self.RELEASE_COMBO = HARDWARE_MAPPING_RELEASE_COMBO
    self.EXIT_COMMAND = HARDWARE_MAPPING_EXIT_COMMAND

    self.simulator = DeviceSimulator()


  def processData(self, data):
    ''' Process raw data from Tartarus '''

    data = data.tolist()

    # Any all-zero packet means the buttons were released. The canonical
    # packet is HARDWARE_MAPPING_RELEASE_COMBO, but shorter reads are fine too.
    if not any(data):
      debugMessage( "User released all buttons" )
      self.simulator.release_held()
      self.old_presses = ""
      return 0

    pressed_keys = []
    for code in data[2:]:
      if code == 0:
        continue
      key = hardware_mapping_normal.get(code)
      if key is None:
        debugMessage( "Unknown key code: %s" % code )
        continue
      pressed_keys.append(key)

    if data[0] != 0:
      special_key = hardware_mapping_special.get(data[0])
      if special_key is None:
        debugMessage( "Unknown special key code: %s" % data[0] )
      else:
        pressed_keys.append(special_key)

    pressed_keys = '-'.join(pressed_keys)
    debugMessage( "User is pressing keys: %s" %  pressed_keys)

    # check for exit command
    if pressed_keys == self.EXIT_COMMAND:
      debugMessage( "Exit command.." )
      self.simulator.release_held()
      return -1

    # handle state change here?
    state = "%s=>%s" % (self.old_presses, pressed_keys)
    if state in state_mapping:
      debugMessage("Found state in mapping :) state:")
      debugMessage( state )

    # Only emit on state changes: the device may send repeated identical
    # reports while a button is held.
    if pressed_keys != self.old_presses:
      self.simulator.simulate(pressed_keys)

    # save old key presses
    self.old_presses = pressed_keys

    return 0
