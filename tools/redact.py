"""Blur sensitive areas in screenshots.

Usage:
  python redact.py ocr <images_root> <ocr_cache.json>
      OCR every image once and cache each text line with its box.

  python redact.py propose <ocr_cache.json> <proposals.json>
      Match sensitive patterns (account IDs, resource IDs, IPs, ARNs,
      emails, DNS names...) against the cached lines -> blur boxes.

  python redact.py apply <src_root> <dst_root> <redactions.json> [more.json ...]
      For every image listed, copy it from src_root, blur each box
      (with a margin) and save it to dst_root. Files are merged, so
      OCR proposals and hand-picked boxes can live in separate files.

redactions.json format:
  {
    "lab-01-iam-ec2-console/images/usercreated.png": [
      {"box": [x1, y1, x2, y2], "what": "account ID in top-right menu"},
      {"box": "top-right-menu", "what": "account name + ID"}
    ]
  }
Coordinates are pixels in the original image. "box" can also be a preset
name (see PRESETS), resolved against the image size.
"""
import json
import os
import re
import sys
from pathlib import Path

from PIL import Image, ImageFilter

MARGIN = 6

SENSITIVE = [
    ("account ID", r"(?<!\d)\d{4}[- ]?\d{4}[- ]?\d{4}(?!\d)"),
    ("access key", r"\b(AKIA|ASIA)[A-Z0-9]{4,}\S*"),
    ("IAM unique ID", r"\bA(IDA|IPA|ROA|GPA|NPA|NVA|CCA)[A-Z0-9]{6,}\S*"),
    ("masked key suffix", r"\*{4,}\S*"),
    ("GUID / token", r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"),
    ("MAC address", r"\b[0-9a-f]{2}(:[0-9a-f]{2}){5}\b"),
    # no leading \b: OCR often reads the console's copy icon as a letter ("Osubnet-...")
    ("ENI attachment ID", r"eni-attach-[0-9a-f]{5,17}\S*"),
    ("ARN", r"arn:aws:\S+"),
    ("instance ID", r"i-[0-9a-f]{5,17}\S*"),
    ("volume ID", r"vol-[0-9a-f]{5,17}\S*"),
    ("snapshot ID", r"snap-[0-9a-f]{5,17}\S*"),
    ("security group ID", r"sg-[0-9a-f]{5,17}\S*"),
    ("VPC ID", r"vpc-[0-9a-f]{5,17}\S*"),
    ("subnet ID", r"subnet-[0-9a-f]{5,17}\S*"),
    ("ENI ID", r"eni-[0-9a-f]{5,17}\S*"),
    ("EFS ID", r"fs-[0-9a-f]{5,17}\S*"),
    ("AMI ID", r"ami-[0-9a-f]{5,17}\S*"),
    ("other resource ID", r"\b(rtb|igw|acl|eipalloc|lt|sgr|fsmt|db|r|e)-[0-9a-f]{5,17}\S*"),
    ("IP address", r"(?<![\d.])\d{1,3}(?:[.,]\d{1,3}){3}(?![\d.])"),
    ("private DNS", r"ip-\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3}\S*"),
    ("public DNS", r"ec2-\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3}\S*"),
    ("email", r"[\w.+-]+@[\w-]+\.[\w.]+"),
    ("ALB DNS", r"\S+-\d{6,}\.\S*elb\.amazonaws\.com"),
    ("ALB DNS (truncated)", r"[A-Za-z0-9-]+-\d{8,10}\.[a-z]{2}-\S*"),
    ("ALB DNS (short)", r"\S*alb-\d{5,}\S*"),
    ("CloudFront domain", r"\b[a-z0-9]{12,14}\.cloudfront\.net"),
    ("ElastiCache endpoint", r"\S+\.cache\.amazonaws\.com\S*"),
    ("ElastiCache endpoint (wrapped)", r"\S*\.[a-z0-9]{6}\.[a-z]{3,4}\d\.cache\S*"),
    ("RDS endpoint", r"\S*\.[a-z0-9]{12}\.[a-z]{2}-[a-z]+-\d\.rds\S*"),
    ("Beanstalk domain", r"\S+\.eba-[a-z0-9]+\S*"),
    ("console URL (account ID / IDs)", r"\S*console\.aws\.amazon\.com\S*"),
    ("KMS key ID", r"\S*y/[0-9a-f]{6,}[0-9a-f-]*"),
    ("long hex / wrapped ID", r"\b[0-9a-f]{12,}\b"),
]
IGNORE_IPS = {"0.0.0.0", "169.254.169.254", "127.0.0.1"}

# Account-specific strings (account alias, IAM user name, key pair names,
# console subdomain, ...) live in a local JSON file that is NOT committed:
#   REDACT_EXTRA=/path/to/extra_patterns.json  ->  [["label", "regex"], ...]
_extra = os.environ.get("REDACT_EXTRA")
if _extra:
    SENSITIVE += [tuple(p) for p in json.loads(Path(_extra).read_text(encoding="utf-8"))]


def ocr(root, out):
    """OCR every image once and cache every text line with its bounding box."""
    from rapidocr_onnxruntime import RapidOCR
    engine = RapidOCR()
    cache = {}
    root = Path(root)
    for img in sorted(root.rglob("*.png")):
        rel = img.relative_to(root).as_posix()
        result, _ = engine(str(img))
        lines = []
        for pts, text, _score in result or []:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            lines.append({"box": [int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1], "text": text})
        cache[rel] = {"size": list(Image.open(img).size), "lines": lines}
        print(f"{rel}: {len(lines)} lines")
    Path(out).write_text(json.dumps(cache, indent=1), encoding="utf-8")


def propose(cache_file, out):
    """Match sensitive patterns against cached OCR lines -> redactions.json."""
    cache = json.loads(Path(cache_file).read_text(encoding="utf-8"))
    proposals = {}
    for rel, data in cache.items():
        found = []
        for line in data["lines"]:
            text = line["text"]
            x1, y1, x2, y2 = line["box"]
            for label, pat in SENSITIVE:
                for m in re.finditer(pat, text):
                    if label == "IP address" and m.group(0).replace(",", ".") in IGNORE_IPS:
                        continue
                    # approximate the sub-box of the match inside the OCR line
                    n = max(len(text), 1)
                    cw = (x2 - x1) / n  # average character width, used as padding
                    sx1 = max(x1, x1 + cw * m.start() - 1.5 * cw)
                    sx2 = min(x2, x1 + cw * m.end() + 1.5 * cw)
                    found.append({"box": [int(sx1), y1, int(sx2) + 1, y2], "what": label, "text": m.group(0)})
        if found:
            proposals[rel] = found
    Path(out).write_text(json.dumps(proposals, indent=1), encoding="utf-8")
    print(f"{len(proposals)} images, {sum(len(v) for v in proposals.values())} areas")


PRESETS = {
    # AWS console account menu (top-right corner, "user @ 1234-5678-9012")
    "top-right-menu": lambda w, h: [int(w * 0.80), 0, w, min(60, h)],
}


def blur_box(im, box):
    w, h = im.size
    x1, y1, x2, y2 = box
    x1, y1 = max(0, x1 - MARGIN), max(0, y1 - MARGIN)
    x2, y2 = min(w, x2 + MARGIN), min(h, y2 + MARGIN)
    if x2 <= x1 or y2 <= y1:
        return
    region = im.crop((x1, y1, x2, y2))
    # pixelate first, then a strong gaussian blur: text cannot be recovered
    small = region.resize((max(1, (x2 - x1) // 12), max(1, (y2 - y1) // 12)), Image.BILINEAR)
    region = small.resize(region.size, Image.NEAREST)
    region = region.filter(ImageFilter.GaussianBlur(radius=max(8, (y2 - y1) // 2)))
    im.paste(region, (x1, y1))


def apply(src_root, dst_root, *cfg_files):
    """Merge one or more redaction files (e.g. OCR-proposed + manual) and blur."""
    cfg = {}
    for f in cfg_files:
        for rel, boxes in json.loads(Path(f).read_text(encoding="utf-8")).items():
            cfg.setdefault(rel, []).extend(boxes)
    for rel, boxes in cfg.items():
        src = Path(src_root) / rel
        dst = Path(dst_root) / rel
        im = Image.open(src)
        im.load()
        mode = im.mode
        im = im.convert("RGB")
        for b in boxes:
            box = b["box"]
            if isinstance(box, str):
                box = PRESETS[box](*im.size)
            blur_box(im, box)
        if mode == "RGBA":
            im = im.convert("RGBA")
        dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst)
        print(f"{rel}: {len(boxes)} area(s) blurred")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "ocr":
        ocr(sys.argv[2], sys.argv[3])
    elif cmd == "propose":
        propose(sys.argv[2], sys.argv[3])
    elif cmd == "apply":
        apply(sys.argv[2], sys.argv[3], *sys.argv[4:])
    else:
        sys.exit(__doc__)
