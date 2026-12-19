import uinput

from tartlib.debug import *

from tartlib.mapping.simulate import *
from tartlib.mapping.remap import *
from tartlib.mapping.output import *
from tartlib.mapping.hexkeys import *


class DeviceSimulator():
  """ Human Interface Simulator class """

  def __init__(self):

    self.device = uinput.Device(SIMULATE_KEYS)
    # D-pad and numbered buttons are held down while pressed, so games see
    # continuous input instead of a single tap. Keep the keys in the order
    # they were pressed: a set would randomize e.g. Shift and 2, typing `2`
    # before the Shift that should turn it into `@`.
    self.held_keys = []


  def release_held(self):
    """ Release every key currently held down """

    if self.held_keys:
      # Reverse order so modifiers stay down until after the keys they modify.
      for code in reversed(self.held_keys):
        self.device.emit(code, 0, syn=False)
      self.device.syn()
      self.held_keys = []


  def simulate(self, pressed_keys):
    """ Emit output for the keys currently held.

        An exact entry in remap_config keeps the old combination behaviour.
        Otherwise each key is mapped on its own, with the held modifier added
        to every output. """

    # Split both separators: '-' joins keys from different report bytes,
    # '+' joins keys reported together in the special byte (e.g. 11+ttop).
    keys = [key for token in pressed_keys.split('-')
                 for key in token.split('+') if key]

    # Explicit multi-key combinations keep working. Single keys and anything
    # involving a holdable button use the keydown/keyup handling below.
    if len(keys) > 1 and pressed_keys in remap_config:
      debugMessage( "Found keys in remap config" )
      self._simulate_value(remap_config[pressed_keys])
      return

    use_modifier = MODIFIER_KEY in keys
    if use_modifier:
      keys.remove(MODIFIER_KEY)

    # Holdable buttons emit keydown once and keyup on release. The wanted list
    # includes CTRL when the modifier is held, so adding/removing 11 changes
    # modifiers without releasing the underlying key. Order is significant:
    # Shift must go down before the digit it shifts, and come up after it.
    hold_keys = [key for key in keys if key in HOLD_KEYS]
    wanted = []
    wanted_codes = set()
    for key in hold_keys:
      modified = use_modifier and key not in MODIFIER_EXEMPT_KEYS
      for code in self._event_codes(remap_config.get(key), modified):
        if code not in wanted_codes:
          wanted_codes.add(code)
          wanted.append(code)

    old_keys = set(self.held_keys)
    for code in reversed(self.held_keys):
      if code not in wanted_codes:
        self.device.emit(code, 0, syn=False)
    for code in wanted:
      if code not in old_keys:
        self.device.emit(code, 1, syn=False)
    if self.held_keys != wanted:
      self.device.syn()
      self.held_keys = wanted
      debugMessage( "Held keys: %s" % '+'.join(hold_keys) )

    keys = [key for key in keys if key not in HOLD_KEYS]

    for key in keys:
      if key not in remap_config:
        debugMessage( "Could not find key in mapping: %s" % key )
        continue
      modified = use_modifier and key not in MODIFIER_EXEMPT_KEYS
      self._simulate_value(remap_config[key], with_modifier=modified)


  def _event_codes(self, mapped_to, with_modifier=False):
    """ Key codes for a plain key or combo meaning, empty for other kinds """

    if mapped_to not in mapping_meaning:
      return []
    meaning = mapping_meaning[mapped_to]
    if meaning.kind == MEAN_PRESS:
      codes = [meaning.args]
    elif meaning.kind in (MEAN_COMBO, MEAN_COMBOS):
      codes = list(meaning.args)
    else:
      return []
    if with_modifier:
      codes = [MODIFIER_KEYCODE] + codes
    return codes


  def _simulate_value(self, mapped_to, with_modifier=False):
    if mapped_to not in mapping_meaning:
      debugMessage( "Key mapped but is not assigned meaning :(" )
      return

    meaning = mapping_meaning[mapped_to]

    if meaning.kind == MEAN_PRESS:
      if with_modifier:
        self.device.emit_combo([MODIFIER_KEYCODE, meaning.args])
      else:
        self.device.emit_click(meaning.args)

    elif meaning.kind == MEAN_PRESSU:
      # Unicode entry already uses ctrl+shift+u, so the modifier is ignored.
      self.press_unicode(meaning.args)

    elif meaning.kind == MEAN_COMBO:
      combo = list(meaning.args)
      if with_modifier:
        combo = [MODIFIER_KEYCODE] + combo
      self.press_combo(combo)

    elif meaning.kind == MEAN_COMBOS:
      combo = list(meaning.args)
      if with_modifier:
        combo = [MODIFIER_KEYCODE] + combo
      self.press_combo(combo, press_space = True)

    elif meaning.kind == MEAN_FUNC:
      # custom stuff
      if meaning.args == "do cool stuff":
        debugMessage("Triggered custom function")

    else:
      debugMessage( "Could not interpret meaning" )


  def press_unicode(self, uni_character):
    # ctrl, shift, u
    self.press_combo(KEY_COMBO_UNICODE)

    # hex characters
    uni_codes_hex = [i for i in hex(ord(uni_character))[2:]]
    for norm_char in uni_codes_hex:
      self.device.emit_click(mapping_hexkeys[norm_char])

    # enter
    self.device.emit_click(uinput.KEY_ENTER)


  def press_combo(self, combo, press_space = False):

    self.device.emit_combo(combo)

    if press_space:
      self.device.emit_click(uinput.KEY_SPACE)
