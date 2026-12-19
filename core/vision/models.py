"""MediaPipe modellerinin yüklenmesi (bir kez, önbellekte).

Modeller: Google MediaPipe Pose Landmarker (full) ve Face Landmarker (blendshape'li),
Apache 2.0 lisanslı; dosyalar models/ klasöründedir.
MediaPipe kurulu değilse available() False döner ve uygulama görsel analizi devre dışı bırakır.
"""
from functools import lru_cache
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent.parent.parent / "models"
POSE_MODEL = MODEL_DIR / "pose_landmarker_full.task"
FACE_MODEL = MODEL_DIR / "face_landmarker.task"


@lru_cache(maxsize=1)
def available():
    try:
        import mediapipe  # noqa: F401
        return POSE_MODEL.exists() and FACE_MODEL.exists()
    except Exception:
        return False


@lru_cache(maxsize=1)
def pose_landmarker():
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    return vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=mpt.BaseOptions(model_asset_path=str(POSE_MODEL)),
        running_mode=vision.RunningMode.IMAGE, num_poses=4,
        min_pose_detection_confidence=0.4, min_pose_presence_confidence=0.4,
    ))


@lru_cache(maxsize=1)
def face_landmarker():
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    return vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mpt.BaseOptions(model_asset_path=str(FACE_MODEL)),
        running_mode=vision.RunningMode.IMAGE, num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=True,
        min_face_detection_confidence=0.4,
    ))


def to_mp_image(rgb):
    import mediapipe as mp
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
