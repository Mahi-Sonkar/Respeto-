import os
import json
from pathlib import Path
from django.conf import settings
from customers.models import Customer

def capture_face_image():
    try:
        import cv2
        import face_recognition
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        cap.release()
        if not ret:
            return None, None
        rgb = frame[:, :, ::-1]
        encodings = face_recognition.face_encodings(rgb)
        if not encodings:
            return None, None
        encoding = encodings[0]
        media_dir = Path(settings.MEDIA_ROOT) / 'faces'
        media_dir.mkdir(parents=True, exist_ok=True)
        file_path = media_dir / 'capture.jpg'
        try:
            import numpy as np
            from PIL import Image
            Image.fromarray(frame).save(str(file_path))
        except Exception:
            return None, None
        return str(file_path.relative_to(settings.MEDIA_ROOT)), json.dumps(encoding.tolist())
    except Exception:
        return None, None

def match_face(encoding_json):
    try:
        import numpy as np
        import face_recognition
        target = np.array(json.loads(encoding_json))
        known = []
        customers = Customer.objects.exclude(face_encoding__isnull=True).exclude(face_encoding='')
        for c in customers:
            try:
                enc = np.array(json.loads(c.face_encoding))
                known.append((c, enc))
            except Exception:
                pass
        if not known:
            return None
        faces = [e for _, e in known]
        results = face_recognition.compare_faces(faces, target, tolerance=0.5)
        for i, r in enumerate(results):
            if r:
                return known[i][0]
        return None
    except Exception:
        return None
