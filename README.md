# Razer-USB-tartarus
Using the Razer Tartarus Chroma on Linux

OpenRazer tools didn't work like I wanted to so I made my own script to interact with the Razer Tartarus Chroma.

## Usage
* Install dependencies in a virtual environment:
  `python3 -m venv venv && venv/bin/pip install python-uinput pyusb`
* USB permissions. Running `sudo venv/bin/python run.py` works with no setup. To run as your normal user (and from the systemd service below), the USB device node must be writable by you. Create a group, add your user to it, then log out and back in (or run `newgrp tartarus`) so the new group membership takes effect:

  ```bash
  sudo groupadd tartarus
  sudo usermod -aG tartarus $USER
  ```

  Then create `/etc/udev/rules.d/99-tartarus.rules`:

  ```
  SUBSYSTEM=="usb", ATTR{idVendor}=="1532", ATTR{idProduct}=="0208", GROUP="tartarus", MODE="0660", TAG+="uaccess"
  ```

  Apply it with `sudo udevadm control --reload-rules && sudo udevadm trigger`, then replug the device (or reboot). `GROUP`/`MODE` give the group ownership and read/write access to the device node; `TAG+="uaccess"` additionally grants access to whoever is active at the desktop via logind. If you already have a group whose member you are (for example `opentartarus`), use that name in the rule instead of creating `tartarus`.
* Change configuration, see below
* Plug in Tartarus, run script:
  `venv/bin/python run.py`
* To quit, hold buttons **12, 13, 14 and 15** together with the **top thumb button** (the small button just above the D-pad, called `ttop` in the config). This shortcut is defined as `HARDWARE_MAPPING_EXIT_COMMAND` in `tartlib/mapping/hardware.py` and is checked before any key output is generated, so nothing gets typed. Ctrl-C, or `systemctl --user stop tartarus.service` when running as a service, do the same thing. See [Quitting](#quitting) below for what happens next.

Run the usbreset.c program if your device starts acting weird.

### Quitting

Quitting only stops the **remapper** — it does not turn the device off. Any held keys are released and the kernel driver is reattached, so the Tartarus immediately works as a normal keyboard again, with no reboot or replug needed.

* **Running manually:** the `venv/bin/python run.py` process exits. Start it again with the same command.
* **Running as a service:** `tartarus.service` stops. Because it exits successfully and the unit uses `Restart=on-failure`, systemd does not restart it automatically. Start it again with `systemctl --user start tartarus.service`; if it is enabled, it will also start at your next login.

Restarting the app or service after a quit works as expected. If you ever see `Could not release device cleanly` in the console or journal, the kernel driver may still be detached — replug the device or run `usbreset.c` as described above.

## Default mapping

Buttons 1-9 type their own digit, button 10 types `0`, and buttons 12-15 type
the shifted digits `@`, `#`, `$`, `%`. The thumb D-pad types the arrow keys,
oriented to the thumb: forward is Up, toward the pinky side is Right. Diagonal
positions emit both arrows together (e.g. forward+right = Up+Right). D-pad
and numbered buttons are held down for as long as the button is pressed, so
movement/actions are continuous in games; the thumb top and bottom buttons
emit a single tap.
The thumb top button types Escape and the thumb bottom button types Tab.

Button 11 is a modifier: on its own it produces nothing, but while it is held
other buttons are emitted with CTRL added (11 + button 1 = Ctrl+1,
11 + button 12 = Ctrl+@). The D-pad is exempt and always emits plain arrows.
It is implemented in software; see `MODIFIER_KEY`, `MODIFIER_KEYCODE` and
`MODIFIER_EXEMPT_KEYS` in `output.py`.

The device's onboard keymaps and keymap indicator lights are not used. This
app detaches the kernel driver, reads the raw button reports and generates its
own uinput events, so the lights remain in whatever state the firmware left
them.

## Configuration

#### 1. Map values in `remap.py`. 

The dictionary remap_config allows you to bind values from the Tartarus input to psuedo values. Only change the values on the right. You can choose random mapping names.

Example:

`"1":	"strange c",`

This maps the 1 on the Tartarus to the psuedo value "strange c"

Example:

`"14-11":	"copy",`

This maps pressing 11 and 14 at the same time to the psuedo value "copy"

#### 2. Change mapping meaning in `output.py`

Use the dictionary `mapping_meaning` to assign meaning to the psuedo values you described in step 1. The following functionality is available:

* MEAN_PRESS - Enter normal character:
  * Example: `"a": CharMeaning(MEAN_PRESS, uinput.KEY_A),`
  * This simulates pressing the a-key

* MEAN_PRESSU - Enter unicode character:
  * Example: `"strange c": CharMeaning(MEAN_PRESSU, u"ç"),`
  * This simulates pressing the unicode character ç. It does so by pressing ctrl+shift+u, then the unicode value in hex, then the enter key. Not that some programs will hijack key combination which could breaks this.

* MEAN_COMBO - Press combination
  * Example: `"&": CharMeaning(MEAN_COMBO, [uinput.KEY_LEFTSHIFT, uinput.KEY_7]),`
  * This simulates pressing shift+7

* MEAN_COMBOS - Press combination and then a space
  * Example: `"\"": CharMeaning(MEAN_COMBOS, [uinput.KEY_LEFTSHIFT, uinput.KEY_APOSTROPHE]),`
  * This simulates pressing shift+7 and then a space
  
* MEAN_FUNC - Trigger custom functionality
  * Example: `"kick_ass_macro":  CharMeaning(MEAN_FUNC, "do cool stuff"),`
  * This just defined custom functionality you can use in `device.py` to create custom macro's
  
A full list of input keys can be found here:
https://github.com/torvalds/linux/blob/master/include/uapi/linux/input-event-codes.h
If you need additional keys make sure they are included in `SIMULATE_KEYS` in `simulate.py`, or the device simulator won't be able to simulate them.

## Running in the background (systemd user service)

On Omarchy, a user service is the cleanest option: it starts with your session,
restarts on crashes, and logs output. Create
`~/.config/systemd/user/tartarus.service`:

```ini
[Unit]
Description=Razer Tartarus Chroma remapper
After=graphical-session.target

[Service]
Type=simple
WorkingDirectory=%h/local/src/Razer-USB-tartarus
ExecStart=%h/local/src/Razer-USB-tartarus/venv/bin/python %h/local/src/Razer-USB-tartarus/run.py
Restart=on-failure
RestartSec=2

[Install]
WantedBy=default.target
```

Then enable it:

```bash
systemctl --user daemon-reload
systemctl --user enable --now tartarus.service
```

Check with `systemctl --user status tartarus.service` and follow logs with
`journalctl --user -u tartarus.service -f`. Stop it with
`systemctl --user stop tartarus.service` and disable autostart with
`systemctl --user disable --now tartarus.service`.

Both Ctrl-C and `systemctl --user stop` now shut down cleanly: held keys are
released and the kernel driver is reattached, so the device keeps working as a
normal keyboard. `Restart=on-failure` means the intentional exit combo won't
make the service restart; see [Quitting](#quitting) for how to start it again.

## Stuff
You can actually to more than with the original Razer software! The original software only allows you to configure one key at a time. But the device supports pressing up to 8 keys at once.

* We get 8 bytes of data
* Starting from byte 3, we get the buttons a user is pressing
* If all bytes are zero, user has released all buttons

You can even program this script to trigger commands when keys are pressed (simoultaniously) in a certain order.
