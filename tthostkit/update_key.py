"""The public half of the key that signs releases. Written by scripts/make_update_key.py; safe to publish.

While this list is empty an update is checked against its checksum only. Once it holds a key, the updater
installs nothing whose checksum list is not signed with one of the keys here. Two keys may be listed while
one replaces the other: the release that adds the new key is still signed with the old one.

Each entry is the 32-byte Ed25519 public key in base64. The private half is a secret of the GitHub repository
(UPDATE_SIGNING_KEY) and is in no file of this project.
"""
PUBLIC_KEYS: tuple[str, ...] = (
    "2tmyeNxlQkc0PZaD8SiJqMqLfxGR6JVQzWckW+ebqts=",
)
