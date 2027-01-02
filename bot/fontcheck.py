"""The owner's fonts (2027-01-02: «لای خۆت هەڵبگرە با هەر بمێنێت بۆ هەموو پۆستەکان»). render.py and reel_make.py call check() first: if a font is
missing or is another file, nothing is drawn. Never work around it, never publish cards in another font: bring the file back from the git history.
"""
import hashlib, pathlib

FONTS = pathlib.Path(__file__).resolve().parent / "fonts"
SUMS = {
    "55_Sarchia_Kurdish.ttf": "940b48fe0f9659c23981934bd8b7a9275061a03c68e981fa4de18f3523bf5235",
    "56_Sarchia_Kurdish_Bold.ttf": "a79b8719c5034cc49e2f404787e80b7128c2eea9e78b088660dcb8c36e425cdf",
    "57_Sarchia_Kurdistan.ttf": "609e6082464fb168e6be6f713637501e29a8bb48b2aafb14e46636927a51216f",
    "91_Sarchia_Taran.ttf": "887cc27b2229a48e9a5b5b58acb58f3b21daee90942612e3ad60da1aef82ea3d",
    "Merienda.ttf": "a91e4d88a50b4f80c7b1f31fe46e376eb87b72247d2a216f5e5be1881340deea",
    "RobotoSlab-Light.ttf": "a35b7520aa070129d38c47a260dc37029c5803f50c5e87af7e4633706b18fb5b",
    "RobotoSlab-Medium.ttf": "6ffdff62c895ff5a1ecc9b6100a2f151886c683732f10d60c69721b311efb5cf",
    "RobotoSlab-Regular.ttf": "2917e8a78b82758d529c3fd205c6339a57fd1ace1b6bcb5d17116b8ef56e35fe",
    "rudawbold.ttf": "44bfd1f2a10f3cdcc04972b0a0094e1cffea186f6c314d921ee9f74a48066286",
}


def check():
    bad = [n for n, h in SUMS.items() if not (FONTS / n).is_file() or hashlib.sha256((FONTS / n).read_bytes()).hexdigest() != h]
    if bad:
        raise SystemExit(f"STOP: fonts missing or changed in bot/fonts: {', '.join(bad)}. Restore them from git (git log -- bot/fonts), then render again.")


if __name__ == "__main__":
    check(); print("fonts ok:", len(SUMS))
