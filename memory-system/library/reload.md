# Check what survived

Use this check when a preference should persist after a page reload.  Find out what the preference belongs to first.  A choice might apply to one document, one browser profile or an account.

For a drawing app with a browser-local theme, start with a fresh test profile.  Keep other tests out of that profile.

| Step | What to record |
|---|---|
| Save a drawing with a blue square in the light theme | The square’s stored fill value and the theme |
| Switch the interface to dark | The theme and the stored fill value again |
| Reload the page and reopen the drawing | The theme should still be dark.  The stored fill value should match the first reading. |
| Open the app in a separate fresh profile with the same light system setting and no account | It should use the default theme if the preference is local to the first profile. |

A darker background can make the square look different.  Read the fill value in the editor or the saved document.  A screenshot alone cannot settle whether the underlying value changed.

Adapt the check to a text editor by changing the toolbar size and recording the saved font size of a paragraph.  [Back to the library](README.md).
