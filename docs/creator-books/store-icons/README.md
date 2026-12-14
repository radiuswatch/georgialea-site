# Store home screen icons (2026-12-14)
One square icon per creator store, served from appplanetusa.com/icons/<creator>-{180,192,512}.png.
`st_head` in portal/creator-store.php picks up any `icons/<creator>-180.png` automatically (versioned with `?v=filemtime`)
and sets the shortcut name to the creator's name. Dog Lovers' icons are in ../doglovers/icons/.
Made from each creator's existing profile photo (Cat Lovers: its cartoon cat). To change one, upload new PNGs with the same names.
After a change, phones keep the old icon until the shortcut is deleted and added again.
