
import json
from pathlib import Path

from app.core.cloudinary import upload_image
from app.core.avatar_catalog import AVATAR_FILES, get_avatar_id


BASE_DIR = Path(__file__).resolve().parents[1]
AVATAR_DIR = BASE_DIR / "data" / "avatars"
OUTPUT_FILE = BASE_DIR / "data" / "avatar_catalog.json"


def main():
    catalog = {}

    for filename in AVATAR_FILES:
        file_path = AVATAR_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(f"Missing avatar: {file_path}")

        avatar_id = get_avatar_id(filename)

        print(f"Uploading {filename}...")

        uploaded = upload_image(
            str(file_path),
            folder="krikbuzz/preset-avatars"
        )

        catalog[avatar_id] = {
            "url": uploaded["url"],
            "public_id": uploaded["public_id"]
        }

        print(f"Uploaded: {avatar_id}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT_FILE.write_text(
        json.dumps(catalog, indent=4),
        encoding="utf-8"
    )

    print(f"\nSuccessfully uploaded {len(catalog)} avatars.")
    print(f"Catalog saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
