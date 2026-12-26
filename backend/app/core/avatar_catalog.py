
AVATAR_FILES = [
    "image_173c7ba0.png",
    "image_24370746.png",
    "image_4be70574.png",
    "image_54c1ba73.png",
    "image_5e4bb37.png",
    "image_602b4e87.png",
    "image_79f6deb8.png",
    "image_8db6146b.png",
    "image_90aed787.png",
    "image_9493d483.png",
    "image_b0e5153d.png",
    "image_b5c7f9db.png",
    "image_bbab0da0.png",
    "image_bd2977ba.png",
    "image_cac73f34.png",
    "image_cddad371.png",
    "image_d1cf0f87.png",
    "image_d5399dd5.png",
    "image_e2d45c4e.png",
    "image_fbed5ab9.png",
]


def get_avatar_id(filename: str) -> str:
    return filename.removesuffix(".png")
