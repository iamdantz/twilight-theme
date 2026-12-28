# Updating a port

Find out what changed. The work differs.

## The target has a new version

1. Gather sources again, for the new version. Do not trust the old ones.
2. Write the new inventory to a temporary file, from the source and not by editing the old one.
3. `port.py diff ports/<target> new-inventory.json` lists keys added, removed, changed and probably renamed. A rename is a guess by name or by effect: confirm it in the changelog or the code.
4. Replace `inventory.json`, move the entries of renamed keys, delete those of removed ones, and map the added ones.
5. Update `target-version` and `sources`, then build, check, and document what changed.

If older versions of the target need the old keys, say in the README which version of the port serves them.

## Twilight Theme has a new version

Run `port.py check`. If it passes, the values the port uses did not change: only the `twilight` field and the README move, as a patch. If it fails, read the CHANGELOG entries since the port's `twilight` version. A new value needs a rebuild; a new rule needs a look at the entries it touches.

## The user reports an error

Reproduce it, and find whether it is the inventory (the key does something else), the map (wrong role) or the template (wrong syntax). Fix it there and rebuild. Never edit `themes/`.

## Version of the port

- **Patch:** a wrong value or document, or a rebuild with a new palette.
- **Minor:** more coverage, or a new version of the target that keeps the old one working.
- **Major:** a file or theme name the user refers to is renamed or removed, or an older version of the target stops working.

A port has its own `CHANGELOG.md`. It never adds an entry to the root one, whose latest version must be the palette's. A tag, if the user asks for one, is `ports/<target>/<version>`: tags that start with `v` publish the fonts.
