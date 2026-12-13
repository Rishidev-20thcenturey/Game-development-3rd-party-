"""Emit one staged CI image in chunks below GitHub annotation size limits."""
from PIL import Image
import base64
import io
import os

i = int(os.environ['S3_FRAME'])
image = Image.open(os.path.join(os.environ['RUNNER_TEMP'], 's3-shots', f'snow_{i}.png')).convert('RGB')
image.thumbnail((400, 225))
data = io.BytesIO()
image.save(data, format='JPEG', quality=50)
encoded = base64.b64encode(data.getvalue()).decode()
chunks = [encoded[j:j + 3000] for j in range(0, len(encoded), 3000)]
if len(chunks) > 10:
    raise RuntimeError('Image exceeds GitHub per-step annotation limit')
for part, chunk in enumerate(chunks):
    print(f'::notice title=S3 image {i} part {part:02d} of {len(chunks):02d}::{chunk}')
