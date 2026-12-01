import sys, glob, os
import numpy as np, cv2
def dark(img):
    inv = 255 - img
    hsv = cv2.cvtColor(inv, cv2.COLOR_BGR2HSV).astype(np.int16)
    hsv[..., 0] = (hsv[..., 0] + 90) % 180               # hue back: green stays green, red stays red
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    out = 10 + out * (238 / 255.0)                         # lift black to #0A0A0D-ish, keep highlights soft
    out[..., 0] += 3
    return np.clip(out, 0, 255).astype(np.uint8)
for d in sys.argv[1:]:
    fs = sorted(glob.glob(os.path.join(d, "*.jpg")))
    for f in fs:
        cv2.imwrite(f, dark(cv2.imread(f)), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(d, len(fs))
