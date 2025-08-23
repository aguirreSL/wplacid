Manual testing checklist for keyboard shortcuts and selection behavior

1) Start the Django server (dev):

   python manage.py runserver

2) Open the app in a browser and verify map loads.

3) Color shortcuts discovery:
   - Open the color menu (C) and hover the color buttons.
   - Confirm the first column shows shortcut hints in the tooltip (0..9).

4) Numeric shortcuts behavior:
   - With color menu open, press 1..9 or 0 and confirm the color changes and lastUsedColor updates.
   - Ensure shortcuts do NOT trigger while typing in any input (e.g., color picker focus).

5) Space multi-select and keyup handling:
   - Hold Space, click or move the mouse to select multiple pixels; release Space and confirm selection stops.
   - Verify there is no double invocation when releasing Space (no duplicate unsets).

6) Favorites quick smoke:
   - Click a pixel when zoomed in; in the pixel info box click the favorite button to add/remove.
   - Confirm favorite appears in /profile/ (if logged in).

7) Zoom and drag regressions:
   - Zoom in/out quickly and verify previews don't flash excessively.
   - Click and drag the map and confirm pixels are not selected while dragging.

Notes:
- If some POST endpoints require CSRF, ensure you are logged in and CSRF cookie is present.
- Run unit tests:

   python manage.py test draw.tests.DrawSmokeTests


