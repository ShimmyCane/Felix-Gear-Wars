"""Set the grown-up code for screen time.

Run it on your own computer, once, and type the code when asked (it is not shown on screen):

    python3 -I tools/screen_code.py

It stores only a salted SHA-256 hash of the code in js/data.js (F.SCREEN.codeHash). The code itself is
never written to the repo. The same hash check is in js/screentime.js. Use at least 6 characters.
Run it again to change the code; the old code stops working.
"""
import getpass
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "js" / "data.js"


def main():
    text = DATA.read_text(encoding="utf-8")
    salt_match = re.search(r"salt: '([^']+)'", text)
    if not salt_match:
        sys.exit("No salt found in js/data.js (F.SCREEN). Nothing changed.")
    salt = salt_match.group(1)
    code = getpass.getpass("New grown-up code (hidden): ")
    if len(code) < 6:
        sys.exit("Use at least 6 characters. Nothing changed.")
    again = getpass.getpass("Type it again: ")
    if code != again:
        sys.exit("The two codes do not match. Nothing changed.")
    digest = hashlib.sha256((salt + code).encode("utf-8")).hexdigest()
    new_text, count = re.subn(r"codeHash: '[0-9a-f]*'", "codeHash: '" + digest + "'", text, count=1)
    if count != 1:
        sys.exit("Could not find codeHash in js/data.js. Nothing changed.")
    DATA.write_text(new_text, encoding="utf-8")
    print("Saved. Commit js/data.js to make it live on the game pages.")


if __name__ == "__main__":
    main()
