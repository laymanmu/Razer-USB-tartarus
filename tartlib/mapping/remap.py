# -*- coding: utf-8 -*-

# Button -> output mapping. Only the values on the right should be changed.
#
# Buttons 1-9 type their own digit, 10 types 0, and 12-15 type the shifted
# digits @ # $ %. The thumb D-pad types the arrow keys.
# Button 11 is the CTRL modifier: held together with another button it adds
# CTRL to that button's output. It has no output of its own, so it is not
# listed here (see MODIFIER_KEY in output.py). The D-pad is exempt from the
# modifier (see MODIFIER_EXEMPT_KEYS in output.py).
remap_config = {

	#FROM   #TO
	"1":	"1",
	"2":	"2",
	"3":	"3",
	"4":	"4",
	"5":	"5",
	"6":	"6",
	"7":	"7",
	"8":	"8",
	"9":	"9",
	"10":	"0",

	"12":	"at",
	"13":	"hash",
	"14":	"dollar",
	"15":	"percent",

	# thumb D-pad
	"up":    "up",
	"right": "right",
	"down":  "down",
	"left":  "left",

	# thumb buttons
	"ttop":    "escape",
	"tbottom": "tab",

}
