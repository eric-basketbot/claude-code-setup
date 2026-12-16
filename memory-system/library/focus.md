# Follow the focus

Use this check when a popup closes from the keyboard.  First find the expected destination in the design for that control.  A dialog, a menu and an editing tool can have different rules.

1. Set the mouse aside.  Navigate to the control with the keyboard and open it.
2. Move focus inside.  Press the documented dismissal key.
3. Check both that the popup closed and that focus reached the expected visible control.
4. Continue with the keyboard.  Record the next control reached.

For the fictional Hours menu, press Escape with a menu item focused.  The Hours button should regain focus.  A test that checks only whether the menu disappeared would miss focus moving to the top of the page.

Record the starting control, keys, expected destination and actual destination.  If the focus indicator is hard to see, inspect the focused element before deciding whether the problem is navigation or styling.

See the [W3C menu button example](https://www.w3.org/WAI/ARIA/apg/patterns/menu-button/examples/menu-button-links/) for this particular keyboard interaction.  [Back to the library](README.md).
