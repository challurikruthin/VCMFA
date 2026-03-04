import numpy as np
from PIL import Image, ImageDraw
import hashlib

def generate_secret_image(username, size=(200, 200), save_path="secret.png"):
    img = Image.new("L", size, color=255)
    draw = ImageDraw.Draw(img)
    draw.rectangle([8, 8, size[0]-8, size[1]-8], outline=0, width=4)
    draw.rectangle([20, 20, size[0]-20, size[1]-20], outline=0, width=1)
    label = username[:8].upper()
    draw.text((size[0]//2 - len(label)*4, size[1]//2 - 8), label, fill=0)
    import random
    random.seed(hash(username) % 10000)
    for _ in range(40):
        x = random.randint(25, size[0]-25)
        y = random.randint(40, size[1]-40)
        draw.rectangle([x, y, x+4, y+4], fill=0)
    img.save(save_path)
    return img

def image_to_binary(img):
    arr = np.array(img.convert("L"))
    return (arr < 128).astype(np.uint8)

def generate_shares(secret_img):
    binary = image_to_binary(secret_img)
    h, w = binary.shape
    share1 = np.random.randint(0, 2, (h, w), dtype=np.uint8)
    share2 = np.where(binary == 0, share1, 1 - share1).astype(np.uint8)
    return share1, share2

def array_to_image(arr):
    return Image.fromarray(((1 - arr) * 255).astype(np.uint8), mode="L")

def save_share(arr, path):
    array_to_image(arr).save(path)

def compute_hash(arr):
    return hashlib.sha256(arr.tobytes()).hexdigest()

def verify_share(uploaded_img_path, stored_hash):
    try:
        img = Image.open(uploaded_img_path)
        arr = image_to_binary(img)
        return compute_hash(arr) == stored_hash
    except Exception:
        return False